# 008 · The cost of inserting a record

Revision `751f829` · CPython 3.14.4 (GCC 15.2.0) · Intel Core i7-10750H · Linux 7.0.0-48-generic x86-64. All 11 tests passed with `python3 -m unittest discover -s tests -v`.

Inserting 64 bytes into an empty 4 KiB page took a median of **1.215 µs**. Filling the same page with a single 4,076-byte record took **1.425 µs**. Both operations decode the header, check capacity, copy the payload, write one slot and update the header. The bytecode contains the same number of instructions for both successful inserts. The size-dependent work happens inside one of those instructions.

## Measured time

Every row gives a median and range of nine trial averages, expressed in nanoseconds per operation. Each trial comprised 128 batches of 128 operations (16,384 calls per engine case). Each case had 2,048 warm-up operations, and each trial shuffled the case order using the same seeded generator. Every insert started with a distinct 4 KiB `bytearray` copied from a template before the timer started. Each payload was an existing `bytes` object. The 128 pages per batch account for 512 KiB of page data. Each batch used a single Python thread and `timeit` with its default cyclic-GC suppression.

| Timed operation | Median (ns/op) | Min–max trial average (ns/op) |
| --- | ---: | ---: |
| Walk inputs (control) | 6.7 | 6.3–7.3 |
| Create an empty page | 335.0 | 317.2–348.5 |
| Read an empty header | 530.1 | 508.7–537.1 |
| Insert 0 B, 0 prior slots | 1216.4 | 1164.9–1249.5 |
| Insert 1 B, 0 prior slots | 1228.5 | 1189.4–1274.8 |
| Insert 64 B, 0 prior slots | 1214.6 | 1181.9–1594.6 |
| Insert 1024 B, 0 prior slots | 1271.8 | 1243.9–1319.0 |
| Insert 4076 B, 0 prior slots | 1425.4 | 1373.5–1463.3 |
| Insert 1 B, 815 prior slots | 1284.0 | 1223.5–1361.4 |
| Reject 2 B, 815 prior slots | 1029.7 | 995.1–1047.6 |

The control measures iteration over the list of pages. All remaining rows time engine calls including loop overhead. The creation row allocates and discards a new page each iteration. The rejection row includes catching `ValueError` in the harness. Timings exclude fixture construction, correctness assertions on successful inserts, unit-test execution, memory tracing and disk I/O. The table reports elapsed time without subtracting the control.

**Payload size.** Zero-byte and 64-byte inserts had similar medians. Even an empty payload requires a header decode, a bounds check, a slot and a header update. The exact-fit insert had a higher median. These cases time the entire operation, so their difference cannot isolate the cost of copying a byte.

**Occupancy and rejection.** With 815 one-byte records, the page has exactly five free bytes. Inserting one byte uses all five once the slot is included. The 1-byte insert took 1,228.5 ns on an empty page and 1,284.0 ns on the nearly full page, with overlapping trial ranges. Asking the same nearly full page to take a 2-byte payload fails by one byte. The 1,029.7 ns rejection median includes header validation and raising and catching the exception. The failed capacity check precedes every page write.

**Comparison with the previous report.** Walkthrough 007 measured 416.8 ns to decode a header on a repeatedly reused empty page. Here the reader walks 128 distinct empty pages per batch and measures 530.1 ns. The two measurements have different access patterns and timing loops. They cannot establish the size or direction of a change in reader performance. [Previous fixtures and results](007-page-header-occupancy.md)

## Follow one exact-fit insert through the bytecode

Start with page ID 513 and `payload = b"x" * 4076`. Its header fields are initially `(513, 0, 4096, 0)`. The line numbers refer to `pydb_vm/io_layer/page.py`.

| Source | CPython instructions on this path | Concrete effect |
| --- | --- | --- |
| Lines 50–51 | Two `CALL 1` instructions | Validate the existing header and obtain the stored length of the bytes payload, 4,076. |
| Lines 52–53 | `BINARY_OP 5 (*)`, `0 (+)`, `10 (-)` | The new slot starts at `16 + 0 × 4 = 16`. The record starts at `4096 − 4076 = 20`. |
| Lines 54–55 | `COMPARE_OP (>)`, `POP_JUMP_IF_FALSE` | The exclusive slot end is 20. Equality with the record start fits. A 4,077-byte payload would make the record start 19 and take the `RAISE_VARARGS` path. |
| Line 57 | `STORE_SLICE` | Replace the bytes in `page[20:4096]` with the payload. This single opcode performs work proportional to payload length. |
| Line 58 | `CALL 4` on `SLOT.pack_into` | Write `14 00 ec 0f` at offsets 16–19. These are 20 and 4,076, each encoded as a little-endian unsigned 16-bit integer. |
| Lines 59–62 | `BINARY_OP 0 (+)`, `CALL 6`, `RETURN_VALUE` | Write the header `(513, 0, 20, 1)` at offset zero and return the previous slot count, 0, as the new record's slot number. |

The other engine functions remain part of the operation. In `empty_page` the ID check loads a folded constant of 4,294,967,296. A `CALL 1` to `bytearray` creates the zeroed page and a `CALL 6` to `pack_into` writes the header. In `read_page_header`, `len` uses the stored buffer length. On a valid page, `unpack_from` reads exactly 16 bytes, `CALL_FUNCTION_EX` passes the four decoded fields to `PageHeader`, and arithmetic plus comparisons check the two boundaries. Neither reader nor inserter loops over earlier slots.

## Memory and scaling

Let P be the page size, L the payload length and S the current number of slots. P is fixed at 4,096 here. The following costs assume the declared built-in types and fixed-width header fields.

| Operation | Time inferred from the implementation | Space |
| --- | --- | --- |
| Create a valid page | Θ(P) in the byte-initialization model | Θ(P) for the returned page and O(1) auxiliary space. |
| Read a valid header | Θ(1) in P and S | O(1) additional space for four integers and fixed-size tuples. It reads directly from the existing page. |
| Insert successfully | Θ(1 + L) in the byte-copy model. Locating the free space takes fixed arithmetic in S. | The existing page consumes L + 4 bytes of its free space. CPython 3.14.4 also uses Θ(1 + L) temporary space for a bytes payload. |
| Reject for insufficient space | Θ(1) in L and S. The engine reads lengths and boundaries and raises before copying the payload. | O(1) auxiliary space for this call at fixed stack depth. The caller already owns the page and payload. |

Why does an in-place update need temporary memory? For a `bytes` source, CPython's bytearray slice assignment builds a temporary bytearray, writes its contents into the destination, then releases it. Because source and destination slice lengths match, the surrounding page bytes stay in place. [CPython 3.14.4 bytearray slice implementation](https://github.com/python/cpython/blob/v3.14.4/Objects/bytearrayobject.c#L741-L770)

**Measured separately.** For each row below, `tracemalloc` was started after creating the empty page and the input payload. The program invoked one insert, read peak traced bytes and stopped tracing. Nine repetitions per length gave these peaks. The totals include all traced allocations made during the call. They do not measure peak process RSS or select an individual allocation by source line.

| Payload (bytes) | Median peak (bytes) | Min–max peak (bytes) |
| ---: | ---: | ---: |
| 0 | 144 | 144–144 |
| 1 | 146 | 146–146 |
| 64 | 209 | 209–209 |
| 1024 | 1169 | 1169–1169 |
| 4076 | 4221 | 4221–4221 |

The 4,076-byte insert peaked at 4,221 traced bytes. For comparison, `sys.getsizeof` measured 4,153 bytes for the page and 80 bytes for the decoded header on this build. Those are shallow object sizes. The pre-existing inputs are excluded from the peak probe.

## What the test bytecode adds

| Test in tests/test_page.py | What the instructions do beyond the engine operation |
| --- | --- |
| `test_binary_layout` | Calls `bytes.fromhex`, constructs the 4,080-byte tail and concatenates it with the header. Comparing two equal whole pages checks Θ(P) bytes. |
| `test_page_id_bounds` | `FOR_ITER` drives two pairs of IDs. Success takes a four-byte slice and calls `int.from_bytes`. Failure exercises `assertRaises`. |
| `test_reads_new_page` | Creates a page before the read and checks all four named fields. |
| `test_reads_full_page_with_one_record` | Builds an independent header, slot and 4,076-byte payload. The concatenations cost Θ(P) before the fixed-size header check. |
| `test_requires_exactly_one_page` | Constructs each candidate buffer and sets up subtest and exception contexts before checking the wrong length. |
| `test_rejects_impossible_region_boundaries` | Loops over four cases, creates a page and overwrites two little-endian fields before calling the reader. |
| `test_two_inserts_preserve_records_and_page_identity` | Writes a nonzero log sequence number, checks two returned slot numbers, and slices and compares both slot entries and payloads. |
| `test_record_and_slot_exactly_fill_page` | Loads the compiled 4,076-byte payload constant. Reading `page[20:]` for the assertion creates a fresh payload-sized slice for comparison. |
| `test_empty_record_still_occupies_a_slot` | Loads an empty bytes constant, inserts it and compares both the decoded header and the four slot bytes. |
| `test_one_byte_short_preserves_every_byte` | Makes a full-page `bytes(page)` snapshot, loads the 4,069-byte payload constant, catches the error and compares the whole page. |
| `test_invalid_header_preserves_every_byte` | Changes the record-start field and takes a full-page snapshot before calling the inserter. The final equality check covers all 4,096 bytes. |

## Reproduce

Save the following block as `/tmp/page_insert_perf.py`. From the repository root run `PYTHONPATH=. python3 /tmp/page_insert_perf.py` with the interpreter identified above. The script runs the timings first and then the memory probe. Trial ranges describe variation in batch averages.

```python
import random
import sys
import tracemalloc
from statistics import median
from timeit import Timer

from pydb_vm.io_layer.page import SLOT, empty_page, insert_record, read_page_header

BATCH = 128
BATCHES = 128
TRIALS = 9
rng = random.Random(513)

empty = empty_page(513)
dense = empty_page(513)
for index in range(815):
    assert insert_record(dense, b"d") == index
assert read_page_header(dense) == (513, 0, 3281, 815)

# Each batch begins with independent copies. timeit runs setup before the clock.
cases = {}
def add_case(name, template, payload, body):
    namespace = dict(globals(), template=template, payload=payload)
    cases[name] = Timer(body, setup="pages = [bytearray(template) for _ in range(BATCH)]",
                        globals=namespace)

add_case("Walk inputs (control)", empty, b"", "for page in pages: pass")
add_case("Create an empty page", empty, b"", "for page in pages: empty_page(513)")
add_case("Read an empty header", empty, b"", "for page in pages: read_page_header(page)")
for prior_slots, template, lengths in [(0, empty, (0, 1, 64, 1024, 4076)), (815, dense, (1,))]:
    for length in lengths:
        payload = b"x" * length
        check = bytearray(template)
        assert insert_record(check, payload) == prior_slots
        new_start = read_page_header(template).record_start - length
        assert read_page_header(check) == (513, 0, new_start, prior_slots + 1)
        assert SLOT.unpack_from(check, 16 + 4 * prior_slots) == (new_start, length)
        assert check[new_start:new_start + length] == payload
        add_case(f"Insert {length} B, {prior_slots} prior slots", template, payload,
                 "for page in pages: insert_record(page, payload)")
rejected = """
for page in pages:
    try:
        insert_record(page, payload)
    except ValueError:
        pass
    else:
        raise AssertionError("unexpected success")
"""
add_case("Reject 2 B, 815 prior slots", dense, b"xx", rejected)

def elapsed_ns(timer, batches):
    seconds = sum(timer.timeit(number=1) for _ in range(batches))
    return seconds * 1e9 / (batches * BATCH)

for timer in cases.values():
    elapsed_ns(timer, 16)
samples = {name: [] for name in cases}
for _ in range(TRIALS):
    order = list(cases)
    rng.shuffle(order)
    for name in order:
        samples[name].append(elapsed_ns(cases[name], BATCHES))

for name, results in samples.items():
    print(f"| {name} | {median(results):.1f} | {min(results):.1f}–{max(results):.1f} |")

# Separate, untimed experiment. Page and payload exist before tracing starts.
def peak_bytes(length):
    page = empty_page(513)
    payload = b"x" * length
    tracemalloc.start()
    try:
        insert_record(page, payload)
        return tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()

for length in (0, 1, 64, 1024, 4076):
    peaks = [peak_bytes(length) for _ in range(9)]
    print(f"| {length} | {median(peaks):.0f} | {min(peaks)}–{max(peaks)} |")
print("Shallow page and header bytes:", sys.getsizeof(empty), sys.getsizeof(read_page_header(empty)))
```

## Complete CPython bytecode

These are baseline instruction listings from Python's `dis` module, including module initialization, class definitions, all engine functions and all 11 tests. Warm execution can specialize instructions. Only process-specific code-object addresses have been removed. Reproduce with `python3 -m dis pydb_vm/io_layer/page.py` and `python3 -m dis tests/test_page.py`.

### pydb_vm/io_layer/page.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Binary layout for a 4 KiB slotted data page.')
              STORE_NAME               0 (__doc__)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Struct',))
              IMPORT_NAME              1 (struct)
              IMPORT_FROM              2 (Struct)
              STORE_NAME               2 (Struct)
              POP_TOP

  4           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('NamedTuple',))
              IMPORT_NAME              3 (typing)
              IMPORT_FROM              4 (NamedTuple)
              STORE_NAME               4 (NamedTuple)
              POP_TOP

  6           LOAD_CONST               3 (4096)
              STORE_NAME               5 (PAGE_SIZE)

  8           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               4 ('<IQHH')
              CALL                     1
              STORE_NAME               6 (PAGE_HEADER)

 10           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               5 ('<HH')
              CALL                     1
              STORE_NAME               7 (SLOT)

 11           LOAD_NAME                7 (SLOT)
              LOAD_ATTR               16 (size)
              STORE_NAME               9 (SLOT_SIZE)

 14           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               6 (<code object PageHeader, file "pydb_vm/io_layer/page.py", line 14>)
              MAKE_FUNCTION
              LOAD_CONST               7 ('PageHeader')
              LOAD_NAME                4 (NamedTuple)
              CALL                     3
              STORE_NAME              10 (PageHeader)

 21           LOAD_CONST               8 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 21>)
              MAKE_FUNCTION
              LOAD_CONST               9 (<code object empty_page, file "pydb_vm/io_layer/page.py", line 21>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              11 (empty_page)

 30           LOAD_CONST              10 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 30>)
              MAKE_FUNCTION
              LOAD_CONST              11 (<code object read_page_header, file "pydb_vm/io_layer/page.py", line 30>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              12 (read_page_header)

 44           LOAD_CONST              12 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 44>)
              MAKE_FUNCTION
              LOAD_CONST              13 (<code object insert_record, file "pydb_vm/io_layer/page.py", line 44>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              13 (insert_record)
              LOAD_CONST              14 (None)
              RETURN_VALUE

Disassembly of <code object PageHeader, file "pydb_vm/io_layer/page.py", line 14>:
  --           MAKE_CELL                0 (__classdict__)

  14           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('PageHeader')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          14
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)
               LOAD_FAST_BORROW         0 (__classdict__)
               BUILD_TUPLE              1
               LOAD_CONST               1 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 14>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_NAME               4 (__annotate_func__)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 14>:
  --           COPY_FREE_VARS           1

  14           RESUME                   0
               LOAD_FAST_BORROW         0 (format)
               LOAD_SMALL_INT           2
               COMPARE_OP             132 (>)
               POP_JUMP_IF_FALSE        3 (to L1)
               NOT_TAKEN
               LOAD_COMMON_CONSTANT     1 (NotImplementedError)
               RAISE_VARARGS            1
       L1:     BUILD_MAP                0

  15           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               1 ('page_id')

  14           STORE_SUBSCR

  16           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               2 ('lsn')

  14           STORE_SUBSCR

  17           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               3 ('record_start')

  14           STORE_SUBSCR

  18           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               4 ('slot_count')

  14           STORE_SUBSCR
               RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 21>:
 21           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('page_id')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('return')
              LOAD_GLOBAL              2 (bytearray)
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object empty_page, file "pydb_vm/io_layer/page.py", line 21>:
 21           RESUME                   0

 23           LOAD_SMALL_INT           0
              LOAD_FAST                0 (page_id)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE        8 (to L1)
              NOT_TAKEN
              LOAD_CONST               2 (4294967296)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L2)
      L1:     POP_TOP

 24   L2:     LOAD_GLOBAL              1 (ValueError + NULL)
              LOAD_CONST               1 ('page ID must fit in an unsigned 32-bit field')
              CALL                     1
              RAISE_VARARGS            1

 25   L3:     LOAD_GLOBAL              3 (bytearray + NULL)
              LOAD_GLOBAL              4 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               1 (page)

 26           LOAD_GLOBAL              6 (PAGE_HEADER)
              LOAD_ATTR                9 (pack_into + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (page_id)
              LOAD_SMALL_INT           0
              LOAD_GLOBAL              4 (PAGE_SIZE)
              LOAD_SMALL_INT           0
              CALL                     6
              POP_TOP

 27           LOAD_FAST_BORROW         1 (page)
              RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 30>:
 30           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('page')
              LOAD_GLOBAL              0 (bytes)
              LOAD_GLOBAL              2 (bytearray)
              BINARY_OP                7 (|)
              LOAD_CONST               2 ('return')
              LOAD_GLOBAL              4 (PageHeader)
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object read_page_header, file "pydb_vm/io_layer/page.py", line 30>:
 30           RESUME                   0

 32           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              LOAD_GLOBAL              2 (PAGE_SIZE)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       32 (to L1)
              NOT_TAKEN

 33           LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               1 ('expected a ')
              LOAD_GLOBAL              2 (PAGE_SIZE)
              FORMAT_SIMPLE
              LOAD_CONST               2 ('-byte page, got ')
              LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              FORMAT_SIMPLE
              LOAD_CONST               3 (' bytes')
              BUILD_STRING             5
              CALL                     1
              RAISE_VARARGS            1

 35   L1:     LOAD_GLOBAL              7 (PageHeader + NULL)
              LOAD_GLOBAL              8 (PAGE_HEADER)
              LOAD_ATTR               11 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              PUSH_NULL
              CALL_FUNCTION_EX
              STORE_FAST               1 (header)

 36           LOAD_GLOBAL              8 (PAGE_HEADER)
              LOAD_ATTR               12 (size)
              LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR               14 (slot_count)
              LOAD_GLOBAL             16 (SLOT_SIZE)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               2 (slots_end)

 37           LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR               18 (record_start)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L2)
              NOT_TAKEN

 38           LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               4 ('record area starts beyond the end of the page')
              CALL                     1
              RAISE_VARARGS            1

 39   L2:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 33 (slots_end, header)
              LOAD_ATTR               18 (record_start)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

 40           LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               5 ('slot directory overlaps the record area')
              CALL                     1
              RAISE_VARARGS            1

 41   L3:     LOAD_FAST_BORROW         1 (header)
              RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 44>:
 44           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('page')
              LOAD_GLOBAL              0 (bytearray)
              LOAD_CONST               2 ('payload')
              LOAD_GLOBAL              2 (bytes)
              LOAD_CONST               3 ('return')
              LOAD_GLOBAL              4 (int)
              BUILD_MAP                3
              RETURN_VALUE

Disassembly of <code object insert_record, file "pydb_vm/io_layer/page.py", line 44>:
 44           RESUME                   0

 50           LOAD_GLOBAL              1 (read_page_header + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              STORE_FAST               2 (header)

 51           LOAD_GLOBAL              3 (len + NULL)
              LOAD_FAST_BORROW         1 (payload)
              CALL                     1
              STORE_FAST               3 (length)

 52           LOAD_GLOBAL              4 (PAGE_HEADER)
              LOAD_ATTR                6 (size)
              LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR                8 (slot_count)
              LOAD_GLOBAL             10 (SLOT_SIZE)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               4 (slot_offset)

 53           LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR               12 (record_start)
              LOAD_FAST_BORROW         3 (length)
              BINARY_OP               10 (-)
              STORE_FAST               5 (record_start)

 54           LOAD_FAST_BORROW         4 (slot_offset)
              LOAD_GLOBAL             10 (SLOT_SIZE)
              BINARY_OP                0 (+)
              LOAD_FAST_BORROW         5 (record_start)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 55           LOAD_GLOBAL             15 (ValueError + NULL)
              LOAD_CONST               1 ('page has insufficient space for the record and its slot')
              CALL                     1
              RAISE_VARARGS            1

 57   L1:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (payload, page)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 82 (record_start, header)
              LOAD_ATTR               12 (record_start)
              STORE_SLICE

 58           LOAD_GLOBAL             16 (SLOT)
              LOAD_ATTR               19 (pack_into + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 4 (page, slot_offset)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 83 (record_start, length)
              CALL                     4
              POP_TOP

 59           LOAD_GLOBAL              4 (PAGE_HEADER)
              LOAD_ATTR               19 (pack_into + NULL|self)

 60           LOAD_FAST_BORROW         0 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR               20 (page_id)
              LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR               22 (lsn)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 82 (record_start, header)
              LOAD_ATTR                8 (slot_count)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)

 59           CALL                     6
              POP_TOP

 62           LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR                8 (slot_count)
              RETURN_VALUE
```

### tests/test_page.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (unittest)
              STORE_NAME               0 (unittest)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('empty_page', 'insert_record', 'read_page_header'))
              IMPORT_NAME              1 (pydb_vm.io_layer.page)
              IMPORT_FROM              2 (empty_page)
              STORE_NAME               2 (empty_page)
              IMPORT_FROM              3 (insert_record)
              STORE_NAME               3 (insert_record)
              IMPORT_FROM              4 (read_page_header)
              STORE_NAME               4 (read_page_header)
              POP_TOP

  6           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               3 (<code object EmptyPageTests, file "tests/test_page.py", line 6>)
              MAKE_FUNCTION
              LOAD_CONST               4 ('EmptyPageTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               10 (TestCase)
              CALL                     3
              STORE_NAME               6 (EmptyPageTests)

 19           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object ReadPageHeaderTests, file "tests/test_page.py", line 19>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('ReadPageHeaderTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               10 (TestCase)
              CALL                     3
              STORE_NAME               7 (ReadPageHeaderTests)

 54           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object InsertRecordTests, file "tests/test_page.py", line 54>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('InsertRecordTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               10 (TestCase)
              CALL                     3
              STORE_NAME               8 (InsertRecordTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object EmptyPageTests, file "tests/test_page.py", line 6>:
  --           MAKE_CELL                0 (__classdict__)

   6           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('EmptyPageTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           6
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

   7           LOAD_CONST               1 (<code object test_binary_layout, file "tests/test_page.py", line 7>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_binary_layout)

  11           LOAD_CONST               2 (<code object test_page_id_bounds, file "tests/test_page.py", line 11>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_page_id_bounds)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_binary_layout, file "tests/test_page.py", line 7>:
  7           RESUME                   0

  8           LOAD_GLOBAL              0 (bytes)
              LOAD_ATTR                3 (fromhex + NULL|self)
              LOAD_CONST               0 ('78 56 34 12  00 00 00 00 00 00 00 00  00 10  00 00')
              CALL                     1
              STORE_FAST               1 (header)

  9           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (empty_page + NULL)
              LOAD_CONST               1 (305419896)
              CALL                     1
              LOAD_FAST_BORROW         1 (header)
              LOAD_GLOBAL              1 (bytes + NULL)
              LOAD_CONST               2 (4080)
              CALL                     1
              BINARY_OP                0 (+)
              CALL                     2
              POP_TOP
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object test_page_id_bounds, file "tests/test_page.py", line 11>:
  11            RESUME                   0

  12            LOAD_CONST               4 ((0, 4294967295))
                GET_ITER
        L1:     FOR_ITER                57 (to L2)
                STORE_FAST               1 (valid)

  13            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (assertEqual + NULL|self)
                LOAD_GLOBAL              2 (int)
                LOAD_ATTR                5 (from_bytes + NULL|self)
                LOAD_GLOBAL              7 (empty_page + NULL)
                LOAD_FAST_BORROW         1 (valid)
                CALL                     1
                LOAD_CONST               1 (slice(None, 4, None))
                BINARY_OP               26 ([])
                LOAD_CONST               2 ('little')
                CALL                     2
                LOAD_FAST_BORROW         1 (valid)
                CALL                     2
                POP_TOP
                JUMP_BACKWARD           59 (to L1)

  12    L2:     END_FOR
                POP_ITER

  14            LOAD_CONST               5 ((-1, 4294967296))
                GET_ITER
        L3:     FOR_ITER                52 (to L6)
                STORE_FAST               2 (invalid)

  15            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertRaises + NULL|self)
                LOAD_GLOBAL             10 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     POP_TOP

  16            LOAD_GLOBAL              7 (empty_page + NULL)
                LOAD_FAST_BORROW         2 (invalid)
                CALL                     1
                POP_TOP

  15    L5:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           54 (to L3)

  14    L6:     END_FOR
                POP_ITER
                LOAD_CONST               3 (None)
                RETURN_VALUE

  15    L7:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L8)
                NOT_TAKEN
                RERAISE                  2
        L8:     POP_TOP
        L9:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD           75 (to L3)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L4 to L5 -> L7 [3] lasti
  L7 to L9 -> L10 [5] lasti

Disassembly of <code object ReadPageHeaderTests, file "tests/test_page.py", line 19>:
  --           MAKE_CELL                0 (__classdict__)

  19           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('ReadPageHeaderTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          19
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  20           LOAD_CONST               1 (<code object test_reads_new_page, file "tests/test_page.py", line 20>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_reads_new_page)

  27           LOAD_CONST               2 (<code object test_reads_full_page_with_one_record, file "tests/test_page.py", line 27>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_reads_full_page_with_one_record)

  34           LOAD_CONST               3 (<code object test_requires_exactly_one_page, file "tests/test_page.py", line 34>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_requires_exactly_one_page)

  39           LOAD_CONST               4 (<code object test_rejects_impossible_region_boundaries, file "tests/test_page.py", line 39>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_rejects_impossible_region_boundaries)
               LOAD_CONST               5 (())
               STORE_NAME               8 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               9 (__classdictcell__)
               LOAD_CONST               6 (None)
               RETURN_VALUE

Disassembly of <code object test_reads_new_page, file "tests/test_page.py", line 20>:
 20           RESUME                   0

 21           LOAD_GLOBAL              1 (read_page_header + NULL)
              LOAD_GLOBAL              3 (empty_page + NULL)
              LOAD_CONST               0 (513)
              CALL                     1
              CALL                     1
              STORE_FAST               1 (header)

 22           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR                6 (page_id)
              LOAD_CONST               0 (513)
              CALL                     2
              POP_TOP

 23           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR                8 (lsn)
              LOAD_SMALL_INT           0
              CALL                     2
              POP_TOP

 24           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR               10 (record_start)
              LOAD_CONST               1 (4096)
              CALL                     2
              POP_TOP

 25           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR               12 (slot_count)
              LOAD_SMALL_INT           0
              CALL                     2
              POP_TOP
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object test_reads_full_page_with_one_record, file "tests/test_page.py", line 27>:
 27           RESUME                   0

 29           LOAD_GLOBAL              0 (bytes)
              LOAD_ATTR                3 (fromhex + NULL|self)
              LOAD_CONST               0 ('01 02 00 00  01 00 00 00 01 00 00 00  14 00  01 00')
              CALL                     1
              STORE_FAST               1 (header)

 30           LOAD_GLOBAL              0 (bytes)
              LOAD_ATTR                3 (fromhex + NULL|self)
              LOAD_CONST               1 ('14 00  ec 0f')
              CALL                     1
              STORE_FAST               2 (slot)

 31           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (header, slot)
              BINARY_OP                0 (+)
              LOAD_GLOBAL              1 (bytes + NULL)
              LOAD_CONST               2 (4076)
              CALL                     1
              BINARY_OP                0 (+)
              STORE_FAST               3 (page)

 32           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (read_page_header + NULL)
              LOAD_FAST_BORROW         3 (page)
              CALL                     1
              LOAD_CONST               4 ((513, 4294967297, 20, 1))
              CALL                     2
              POP_TOP
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object test_requires_exactly_one_page, file "tests/test_page.py", line 34>:
  34            RESUME                   0

  35            LOAD_CONST               3 ((0, 16, 4095, 4097))
                GET_ITER
        L1:     FOR_ITER                96 (to L6)
                STORE_FAST               1 (length)

  36            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (subTest + NULL|self)
                LOAD_FAST_BORROW         1 (length)
                LOAD_CONST               1 (('length',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                3 (assertRaises + NULL|self)
                LOAD_GLOBAL              4 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  37            LOAD_GLOBAL              7 (read_page_header + NULL)
                LOAD_GLOBAL              9 (bytes + NULL)
                LOAD_FAST_BORROW         1 (length)
                CALL                     1
                CALL                     1
                POP_TOP

  36    L4:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
        L5:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           98 (to L1)

  35    L6:     END_FOR
                POP_ITER
                LOAD_CONST               2 (None)
                RETURN_VALUE

  36    L7:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L8)
                NOT_TAKEN
                RERAISE                  2
        L8:     POP_TOP
        L9:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 30 (to L5)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  36   L11:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L12)
                NOT_TAKEN
                RERAISE                  2
       L12:     POP_TOP
       L13:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD          138 (to L1)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L11 [3] lasti
  L3 to L4 -> L7 [5] lasti
  L4 to L5 -> L11 [3] lasti
  L7 to L9 -> L10 [7] lasti
  L9 to L11 -> L11 [3] lasti
  L11 to L13 -> L14 [5] lasti

Disassembly of <code object test_rejects_impossible_region_boundaries, file "tests/test_page.py", line 39>:
  39            RESUME                   0

  40            LOAD_CONST               7 (((4097, 0), (15, 0), (19, 1), (4096, 1021)))
                GET_ITER
        L1:     FOR_ITER               142 (to L6)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   18 (start, count)

  46            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (subTest + NULL|self)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (start, count)
                LOAD_CONST               1 (('start', 'count'))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  47            LOAD_GLOBAL              3 (empty_page + NULL)
                LOAD_CONST               2 (513)
                CALL                     1
                STORE_FAST               3 (page)

  48            LOAD_FAST_BORROW         1 (start)
                LOAD_ATTR                5 (to_bytes + NULL|self)
                LOAD_SMALL_INT           2
                LOAD_CONST               3 ('little')
                CALL                     2
                LOAD_FAST_BORROW         3 (page)
                LOAD_CONST               4 (slice(12, 14, None))
                STORE_SUBSCR

  49            LOAD_FAST_BORROW         2 (count)
                LOAD_ATTR                5 (to_bytes + NULL|self)
                LOAD_SMALL_INT           2
                LOAD_CONST               3 ('little')
                CALL                     2
                LOAD_FAST_BORROW         3 (page)
                LOAD_CONST               5 (slice(14, 16, None))
                STORE_SUBSCR

  50            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaises + NULL|self)
                LOAD_GLOBAL              8 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  51            LOAD_GLOBAL             11 (read_page_header + NULL)
                LOAD_FAST_BORROW         3 (page)
                CALL                     1
                POP_TOP

  50    L4:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  46    L5:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD          144 (to L1)

  40    L6:     END_FOR
                POP_ITER
                LOAD_CONST               6 (None)
                RETURN_VALUE

  50    L7:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L8)
                NOT_TAKEN
                RERAISE                  2
        L8:     POP_TOP
        L9:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 30 (to L5)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  46   L11:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L12)
                NOT_TAKEN
                RERAISE                  2
       L12:     POP_TOP
       L13:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD          184 (to L1)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L11 [3] lasti
  L3 to L4 -> L7 [5] lasti
  L4 to L5 -> L11 [3] lasti
  L7 to L9 -> L10 [7] lasti
  L9 to L11 -> L11 [3] lasti
  L11 to L13 -> L14 [5] lasti

Disassembly of <code object InsertRecordTests, file "tests/test_page.py", line 54>:
  --           MAKE_CELL                0 (__classdict__)

  54           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('InsertRecordTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          54
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  55           LOAD_CONST               1 (<code object test_two_inserts_preserve_records_and_page_identity, file "tests/test_page.py", line 55>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_two_inserts_preserve_records_and_page_identity)

  67           LOAD_CONST               2 (<code object test_record_and_slot_exactly_fill_page, file "tests/test_page.py", line 67>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_record_and_slot_exactly_fill_page)

  75           LOAD_CONST               3 (<code object test_empty_record_still_occupies_a_slot, file "tests/test_page.py", line 75>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_empty_record_still_occupies_a_slot)

  81           LOAD_CONST               4 (<code object test_one_byte_short_preserves_every_byte, file "tests/test_page.py", line 81>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_one_byte_short_preserves_every_byte)

  90           LOAD_CONST               5 (<code object test_invalid_header_preserves_every_byte, file "tests/test_page.py", line 90>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_invalid_header_preserves_every_byte)
               LOAD_CONST               6 (())
               STORE_NAME               9 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              10 (__classdictcell__)
               LOAD_CONST               7 (None)
               RETURN_VALUE

Disassembly of <code object test_two_inserts_preserve_records_and_page_identity, file "tests/test_page.py", line 55>:
 55           RESUME                   0

 56           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_CONST               0 (513)
              CALL                     1
              STORE_FAST               1 (page)

 57           LOAD_CONST              11 (4294967297)
              STORE_FAST               2 (lsn)

 58           LOAD_FAST_BORROW         2 (lsn)
              LOAD_ATTR                3 (to_bytes + NULL|self)
              LOAD_SMALL_INT           8
              LOAD_CONST               1 ('little')
              CALL                     2
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               2 (slice(4, 12, None))
              STORE_SUBSCR

 60           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (insert_record + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               3 (b'cat')
              CALL                     2
              LOAD_SMALL_INT           0
              CALL                     2
              POP_TOP

 61           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (insert_record + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               4 (b'\x00\xff')
              CALL                     2
              LOAD_SMALL_INT           1
              CALL                     2
              POP_TOP

 62           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              9 (read_page_header + NULL)
              LOAD_FAST_BORROW         1 (page)
              CALL                     1
              LOAD_CONST               0 (513)
              LOAD_FAST_BORROW         2 (lsn)
              LOAD_CONST               5 (4091)
              LOAD_SMALL_INT           2
              BUILD_TUPLE              4
              CALL                     2
              POP_TOP

 64           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               6 (slice(16, 24, None))
              BINARY_OP               26 ([])
              LOAD_GLOBAL             10 (bytes)
              LOAD_ATTR               13 (fromhex + NULL|self)
              LOAD_CONST               7 ('fd 0f 03 00  fb 0f 02 00')
              CALL                     1
              CALL                     2
              POP_TOP

 65           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               8 (slice(4091, None, None))
              BINARY_OP               26 ([])
              LOAD_CONST               9 (b'\x00\xffcat')
              CALL                     2
              POP_TOP
              LOAD_CONST              10 (None)
              RETURN_VALUE

Disassembly of <code object test_record_and_slot_exactly_fill_page, file "tests/test_page.py", line 67>:
 67           RESUME                   0

 68           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_SMALL_INT           7
              CALL                     1
              STORE_FAST               1 (page)

 69           LOAD_CONST               5 (b'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx')
              STORE_FAST               2 (payload)

 70           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_GLOBAL              5 (insert_record + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, payload)
              CALL                     2
              LOAD_SMALL_INT           0
              CALL                     2
              POP_TOP

 71           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (read_page_header + NULL)
              LOAD_FAST_BORROW         1 (page)
              CALL                     1
              LOAD_CONST               6 ((7, 0, 20, 1))
              CALL                     2
              POP_TOP

 72           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               1 (slice(16, 20, None))
              BINARY_OP               26 ([])
              LOAD_GLOBAL              8 (bytes)
              LOAD_ATTR               11 (fromhex + NULL|self)
              LOAD_CONST               2 ('14 00 ec 0f')
              CALL                     1
              CALL                     2
              POP_TOP

 73           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               3 (slice(20, None, None))
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         2 (payload)
              CALL                     2
              POP_TOP
              LOAD_CONST               4 (None)
              RETURN_VALUE

Disassembly of <code object test_empty_record_still_occupies_a_slot, file "tests/test_page.py", line 75>:
 75           RESUME                   0

 76           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_SMALL_INT           0
              CALL                     1
              STORE_FAST               1 (page)

 77           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_GLOBAL              5 (insert_record + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               1 (b'')
              CALL                     2
              LOAD_SMALL_INT           0
              CALL                     2
              POP_TOP

 78           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (read_page_header + NULL)
              LOAD_FAST_BORROW         1 (page)
              CALL                     1
              LOAD_CONST               5 ((0, 0, 4096, 1))
              CALL                     2
              POP_TOP

 79           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               2 (slice(16, 20, None))
              BINARY_OP               26 ([])
              LOAD_GLOBAL              8 (bytes)
              LOAD_ATTR               11 (fromhex + NULL|self)
              LOAD_CONST               3 ('00 10 00 00')
              CALL                     1
              CALL                     2
              POP_TOP
              LOAD_CONST               4 (None)
              RETURN_VALUE

Disassembly of <code object test_one_byte_short_preserves_every_byte, file "tests/test_page.py", line 81>:
  81           RESUME                   0

  82           LOAD_GLOBAL              1 (empty_page + NULL)
               LOAD_SMALL_INT           0
               CALL                     1
               STORE_FAST               1 (page)

  83           LOAD_GLOBAL              3 (insert_record + NULL)
               LOAD_FAST_BORROW         1 (page)
               LOAD_CONST               1 (b'kept')
               CALL                     2
               POP_TOP

  84           LOAD_GLOBAL              5 (bytes + NULL)
               LOAD_FAST_BORROW         1 (page)
               CALL                     1
               STORE_FAST               2 (before)

  86           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                7 (assertRaises + NULL|self)
               LOAD_GLOBAL              8 (ValueError)
               CALL                     1
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     POP_TOP

  87           LOAD_GLOBAL              3 (insert_record + NULL)
               LOAD_FAST_BORROW         1 (page)
               LOAD_CONST               3 (b'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx')
               CALL                     2
               POP_TOP

  86   L2:     LOAD_CONST               2 (None)
               LOAD_CONST               2 (None)
               LOAD_CONST               2 (None)
               CALL                     3
               POP_TOP

  88   L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               11 (assertEqual + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, before)
               CALL                     2
               POP_TOP
               LOAD_CONST               2 (None)
               RETURN_VALUE

  86   L4:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L5)
               NOT_TAKEN
               RERAISE                  2
       L5:     POP_TOP
       L6:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               JUMP_BACKWARD_NO_INTERRUPT 35 (to L3)

  --   L7:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L4 [2] lasti
  L4 to L6 -> L7 [4] lasti

Disassembly of <code object test_invalid_header_preserves_every_byte, file "tests/test_page.py", line 90>:
  90           RESUME                   0

  91           LOAD_GLOBAL              1 (empty_page + NULL)
               LOAD_SMALL_INT           0
               CALL                     1
               STORE_FAST               1 (page)

  92           LOAD_CONST               1 (4097)
               LOAD_ATTR                3 (to_bytes + NULL|self)
               LOAD_SMALL_INT           2
               LOAD_CONST               2 ('little')
               CALL                     2
               LOAD_FAST_BORROW         1 (page)
               LOAD_CONST               3 (slice(12, 14, None))
               STORE_SUBSCR

  93           LOAD_GLOBAL              5 (bytes + NULL)
               LOAD_FAST_BORROW         1 (page)
               CALL                     1
               STORE_FAST               2 (before)

  94           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                7 (assertRaises + NULL|self)
               LOAD_GLOBAL              8 (ValueError)
               CALL                     1
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     POP_TOP

  95           LOAD_GLOBAL             11 (insert_record + NULL)
               LOAD_FAST_BORROW         1 (page)
               LOAD_CONST               4 (b'x')
               CALL                     2
               POP_TOP

  94   L2:     LOAD_CONST               5 (None)
               LOAD_CONST               5 (None)
               LOAD_CONST               5 (None)
               CALL                     3
               POP_TOP

  96   L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               13 (assertEqual + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, before)
               CALL                     2
               POP_TOP
               LOAD_CONST               5 (None)
               RETURN_VALUE

  94   L4:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L5)
               NOT_TAKEN
               RERAISE                  2
       L5:     POP_TOP
       L6:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               JUMP_BACKWARD_NO_INTERRUPT 35 (to L3)

  --   L7:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L4 [2] lasti
  L4 to L6 -> L7 [4] lasti
```

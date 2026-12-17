# 007 · What does a full page cost to read?

CPython 3.14.4 (GCC 15.2.0), Linux 7.0.0-43-generic x86-64, Intel Core i7-10750H. Measured repository revision `887e38c`. The engine and its six tests have the same source as revision `22a41dd` in [report 006](006-page-performance.md). All six tests passed with `python3 -m unittest discover -s tests -v`.

## Repeat of the previous measurements

Each median and range below summarizes nine trial averages, in nanoseconds per operation. Each trial timed 100,000 operations on one thread after a 10,000-operation warm-up per case. A seeded shuffle interleaved the cases. Python's `timeit` uses a wall clock and disables cyclic garbage collection during timing. Timings include the loop and release of discarded results. Fixtures for isolated reads and writes were built before the clock started. All data were in memory.

| Operation | Median (ns/op) | Min–max trial average (ns/op) |
| --- | ---: | ---: |
| Create empty page | 306.8 | 306.1–309.9 |
| Read empty header | 420.5 | 414.2–427.4 |
| Read one-slot header | 423.1 | 411.6–570.6 |
| Create and read | 766.4 | 759.4–781.1 |
| Allocate zeroed page | 160.0 | 158.9–163.5 |
| Pack existing header | 78.1 | 76.7–84.4 |
| Unpack four fields | 71.0 | 70.1–72.3 |
| Reject short page | 420.8 | 413.3–424.9 |
| Reject overlap | 627.7 | 618.1–632.9 |

The first four rows time successful engine calls. The next three measure the individual built-ins on which the engine relies. The last two include catching the engine's exception. A 4,095-byte input fails the length test and pays for formatting the error string. The overlap case gets as far as unpacking the header, constructing the named tuple and checking the computed boundary. The suite's assertions, import time and file I/O are outside these timings.

The previous run measured 300.0 ns for creation and 419.0 ns for an empty header read. This run measured 306.8 ns and 420.5 ns under the same protocol. Each pair of trial ranges overlaps. The one-slot case reached 570.6 ns in its slowest trial. These ranges describe variation across batches and give no individual-call tail latency.

## Does slot count change the work?

For a separate experiment, build three valid pages once, each with the same ID, length, buffer type and log sequence number. Give every occupied slot a single byte of payload. At 816 slots, the directory ends at offset `16 + 816 × 4 = 3280` and the records begin at `4096 − 816 = 3280`. Every byte is accounted for. The fixture code places the slots and records directly in the buffer. Only `read_page_header(page)` is timed with the same warm-up and trial sizes as above.

| Occupied slots | Median (ns/read) | Min–max trial average (ns/read) |
| ---: | ---: | ---: |
| 0 | 416.8 | 411.7–475.9 |
| 1 | 415.4 | 411.8–421.8 |
| 816 | 432.4 | 428.5–436.6 |

**Observed.** The full page took 15.6 ns longer per read at the median than the empty page in this experiment. The ranges overlap. Both medians measure decoding the header and checking region boundaries. Individual slot offsets and record contents are outside that operation.

**Inferred from the code.** Across those inputs, `unpack_from` still reads bytes 0–15 and returns four integers. The reader uses the decoded slot count once in a multiplication, adds the header size, and compares offsets. That fixed sequence explains why 816 records can fit without adding 816 iterations. The experiment does not isolate a cause for the timing difference.

## From source to CPython instructions

| Source in pydb_vm/io_layer/page.py | Instructions on the relevant path | What happens for page ID 513 |
| --- | --- | --- |
| Lines 20–23, validate the ID | `COMPARE_OP`, conditional jumps, `LOAD_CONST (4294967296)` | Both comparisons pass. The compiler folded `2**32` into a constant. An invalid ID jumps to `RAISE_VARARGS` before any page is created. |
| Line 24, `bytearray(PAGE_SIZE)` | `LOAD_GLOBAL (bytearray)`, `LOAD_GLOBAL (PAGE_SIZE)`, `CALL 1` | One call requests 4,096 zero-initialized bytes. The work inside the allocator has no separate Python opcode for each byte. |
| Lines 25–26, write and return | `LOAD_ATTR (pack_into)`, `CALL 6`, `POP_TOP`, `RETURN_VALUE` | The arguments are the destination, offset 0 and four field values. The call writes a 16-byte header in place. `POP_TOP` discards its return value, `None`. The function returns the page. |
| Lines 31–32, check input length | `CALL 1` for `len`, `COMPARE_OP`, conditional jump | Built-in bytes and bytearray store their length. A 4,096-byte buffer proceeds to decoding. A bad length reaches formatting and raises. |
| Line 34, decode fields | `LOAD_ATTR (unpack_from)`, `CALL 1`, `CALL_FUNCTION_EX` | The first call decodes four fields beginning at offset 0. The second passes those fields positionally to `PageHeader`. The decoded result on the dense fixture is `(513, 0, 3280, 816)`. |
| Lines 35–40, validate and return | `BINARY_OP 5 (*)`, `BINARY_OP 0 (+)`, two `COMPARE_OP` instructions, `RETURN_VALUE` | The dense fixture passes both checks. Its record start is within the page, and equality of the two boundaries is allowed. |

## Runtime and memory

Treat page capacity as **P** bytes and the number of slots as **S**. This format fixes P at 4,096.

- **Creation.** A successful call requests P zero-initialized payload bytes and overwrites the first 16. In a byte-cost model, initializing and retaining the returned buffer takes Θ(P) work and Θ(P) space, with O(1) additional working space. The allocator and operating system can influence elapsed initialization time. Holding N pages retains N × 4,096 payload bytes plus Python overhead.
- **Header reading.** Looking up the buffer length and decoding fixed-width fields takes O(1) time in P and S. The temporary four-item tuple, the returned named tuple and the decoded bounded-width integers take O(1) additional space. The reader accesses the original buffer directly. Holding an existing page still costs Θ(P) space to its owner.
- **Measured object sizes.** `sys.getsizeof` returned 4,153 bytes for the page bytearray and 80 bytes for the decoded header. These are shallow sizes. The header figure excludes separately referenced integers, and neither value measures peak process memory.

## Reading the tests' bytecode

| Test method | Instructions and their cost |
| --- | --- |
| `test_binary_layout` | `CALL` builds the expected header and zero-filled tail. `BINARY_OP (+)` concatenates the expected bytes, then `assertEqual` checks the complete page. Building and comparing the successful fixture costs Θ(P). |
| `test_page_id_bounds` | `FOR_ITER` drives each pair of boundary cases. On success a four-byte slice is copied with `BINARY_OP ([])` and decoded with `int.from_bytes`. The two error cases enter `assertRaises` before calling the writer. |
| `test_reads_new_page` | Two `CALL 1` instructions create the page and read its header. Four `LOAD_ATTR` field accesses feed four assertions. Page creation accounts for the Θ(P) work. |
| `test_reads_full_page_with_one_record` | Two `BINARY_OP (+)` instructions assemble a complete page around an independently encoded header and slot. The 4,076-byte payload makes fixture construction Θ(P). The subsequent header read has fixed cost. |
| `test_requires_exactly_one_page` | `FOR_ITER` tests four lengths. `bytes(length)` constructs each example inside a subtest before the reader rejects it. The benchmark's short-page rejection uses a prebuilt buffer. |
| `test_rejects_impossible_region_boundaries` | Each iteration creates a page, writes two little-endian fields using two `STORE_SUBSCR` operations, and invokes the reader under `assertRaises`. The suite's setup cost includes initializing the fresh page each time. |

## Reproduce

Run each block from the repository root using `python3 -`, or save each as a script and run `PYTHONPATH=. python3 /path/to/script.py`. The two experiments ran in separate processes in the order shown. The first uses the exact timing script from report 006.

### Baseline

```python
import random
import statistics
import sys
import timeit
from pydb_vm.io_layer.page import PAGE_HEADER, empty_page, read_page_header

empty = empty_page(513)
full = bytearray(empty)
PAGE_HEADER.pack_into(full, 0, 513, 0, 4092, 1)
full[16:20] = bytes.fromhex("fc 0f 04 00")
full[4092:] = b"data"
short = bytes(4095)
overlap = bytearray(empty)
PAGE_HEADER.pack_into(overlap, 0, 513, 0, 19, 1)

cases = {
    "Create empty page": "empty_page(513)",
    "Read empty header": "read_page_header(empty)",
    "Read one-slot header": "read_page_header(full)",
    "Create and read": "read_page_header(empty_page(513))",
    "Allocate zeroed page": "bytearray(4096)",
    "Pack existing header": "PAGE_HEADER.pack_into(empty, 0, 513, 0, 4096, 0)",
    "Unpack four fields": "PAGE_HEADER.unpack_from(empty)",
    "Reject short page": "try:\n read_page_header(short)\nexcept ValueError:\n pass",
    "Reject overlap": "try:\n read_page_header(overlap)\nexcept ValueError:\n pass",
}
timers = {key: timeit.Timer(stmt, globals=globals()) for key, stmt in cases.items()}
samples = {key: [] for key in cases}
for timer in timers.values():
    timer.timeit(10_000)
rng = random.Random(513)
for trial in range(9):
    order = list(cases)
    rng.shuffle(order)
    for key in order:
        samples[key].append(timers[key].timeit(100_000) * 1e9 / 100_000)
for key, ns in samples.items():
    print(f"| {key} | {statistics.median(ns):.1f} | {min(ns):.1f}–{max(ns):.1f} |")
print("Shallow sizes (page, decoded header):",
      sys.getsizeof(empty), sys.getsizeof(read_page_header(empty)))
```

### Page occupancy

```python
from random import Random
from statistics import median
from struct import Struct
from timeit import Timer
from pydb_vm.io_layer.page import PAGE_HEADER, PAGE_SIZE, SLOT_SIZE, empty_page, read_page_header

slot = Struct("<HH")
counts = (0, 1, 816)
timers = {}
samples = {count: [] for count in counts}
for count in counts:
    page = empty_page(513)
    PAGE_HEADER.pack_into(page, 0, 513, 0, PAGE_SIZE - count, count)
    for i in range(count):
        offset = PAGE_SIZE - i - 1
        slot.pack_into(page, PAGE_HEADER.size + i * SLOT_SIZE, offset, 1)
        page[offset] = 65
    assert read_page_header(page) == (513, 0, PAGE_SIZE - count, count)
    timers[count] = Timer("read_page_header(page)",
                          globals={"page": page, "read_page_header": read_page_header})

rng = Random(513)
for timer in timers.values():
    timer.timeit(10_000)
for trial in range(9):
    order = list(counts)
    rng.shuffle(order)
    for count in order:
        samples[count].append(timers[count].timeit(100_000) * 1e9 / 100_000)
for count, ns in samples.items():
    print(f"| {count} | {median(ns):.1f} | {min(ns):.1f}–{max(ns):.1f} |")
```

## Full interpreter bytecode

The listings show the CPython baseline bytecode with source line numbers. A warmed interpreter may specialize instructions. Module and class setup are included, along with the six test methods. Process-specific code object addresses have been removed for readability. Reproduce with `python3 -m dis pydb_vm/io_layer/page.py` and `python3 -m dis tests/test_page.py`.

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

 10           LOAD_SMALL_INT           4
              STORE_NAME               7 (SLOT_SIZE)

 13           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object PageHeader, file "pydb_vm/io_layer/page.py", line 13>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('PageHeader')
              LOAD_NAME                4 (NamedTuple)
              CALL                     3
              STORE_NAME               8 (PageHeader)

 20           LOAD_CONST               7 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 20>)
              MAKE_FUNCTION
              LOAD_CONST               8 (<code object empty_page, file "pydb_vm/io_layer/page.py", line 20>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME               9 (empty_page)

 29           LOAD_CONST               9 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 29>)
              MAKE_FUNCTION
              LOAD_CONST              10 (<code object read_page_header, file "pydb_vm/io_layer/page.py", line 29>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              10 (read_page_header)
              LOAD_CONST              11 (None)
              RETURN_VALUE

Disassembly of <code object PageHeader, file "pydb_vm/io_layer/page.py", line 13>:
  --           MAKE_CELL                0 (__classdict__)

  13           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('PageHeader')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          13
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)
               LOAD_FAST_BORROW         0 (__classdict__)
               BUILD_TUPLE              1
               LOAD_CONST               1 (<code object __annotate__, file "pydb_vm/io_layer/page.py", line 13>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_NAME               4 (__annotate_func__)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 13>:
  --           COPY_FREE_VARS           1

  13           RESUME                   0
               LOAD_FAST_BORROW         0 (format)
               LOAD_SMALL_INT           2
               COMPARE_OP             132 (>)
               POP_JUMP_IF_FALSE        3 (to L1)
               NOT_TAKEN
               LOAD_COMMON_CONSTANT     1 (NotImplementedError)
               RAISE_VARARGS            1
       L1:     BUILD_MAP                0

  14           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               1 ('page_id')

  13           STORE_SUBSCR

  15           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               2 ('lsn')

  13           STORE_SUBSCR

  16           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               3 ('record_start')

  13           STORE_SUBSCR

  17           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (int)
               COPY                     2
               LOAD_CONST               4 ('slot_count')

  13           STORE_SUBSCR
               RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 20>:
 20           RESUME                   0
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

Disassembly of <code object empty_page, file "pydb_vm/io_layer/page.py", line 20>:
 20           RESUME                   0

 22           LOAD_SMALL_INT           0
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

 23   L2:     LOAD_GLOBAL              1 (ValueError + NULL)
              LOAD_CONST               1 ('page ID must fit in an unsigned 32-bit field')
              CALL                     1
              RAISE_VARARGS            1

 24   L3:     LOAD_GLOBAL              3 (bytearray + NULL)
              LOAD_GLOBAL              4 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               1 (page)

 25           LOAD_GLOBAL              6 (PAGE_HEADER)
              LOAD_ATTR                9 (pack_into + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (page_id)
              LOAD_SMALL_INT           0
              LOAD_GLOBAL              4 (PAGE_SIZE)
              LOAD_SMALL_INT           0
              CALL                     6
              POP_TOP

 26           LOAD_FAST_BORROW         1 (page)
              RETURN_VALUE

Disassembly of <code object __annotate__, file "pydb_vm/io_layer/page.py", line 29>:
 29           RESUME                   0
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

Disassembly of <code object read_page_header, file "pydb_vm/io_layer/page.py", line 29>:
 29           RESUME                   0

 31           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              LOAD_GLOBAL              2 (PAGE_SIZE)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       32 (to L1)
              NOT_TAKEN

 32           LOAD_GLOBAL              5 (ValueError + NULL)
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

 34   L1:     LOAD_GLOBAL              7 (PageHeader + NULL)
              LOAD_GLOBAL              8 (PAGE_HEADER)
              LOAD_ATTR               11 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              PUSH_NULL
              CALL_FUNCTION_EX
              STORE_FAST               1 (header)

 35           LOAD_GLOBAL              8 (PAGE_HEADER)
              LOAD_ATTR               12 (size)
              LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR               14 (slot_count)
              LOAD_GLOBAL             16 (SLOT_SIZE)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               2 (slots_end)

 36           LOAD_FAST_BORROW         1 (header)
              LOAD_ATTR               18 (record_start)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L2)
              NOT_TAKEN

 37           LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               4 ('record area starts beyond the end of the page')
              CALL                     1
              RAISE_VARARGS            1

 38   L2:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 33 (slots_end, header)
              LOAD_ATTR               18 (record_start)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

 39           LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               5 ('slot directory overlaps the record area')
              CALL                     1
              RAISE_VARARGS            1

 40   L3:     LOAD_FAST_BORROW         1 (header)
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
              LOAD_CONST               2 (('empty_page', 'read_page_header'))
              IMPORT_NAME              1 (pydb_vm.io_layer.page)
              IMPORT_FROM              2 (empty_page)
              STORE_NAME               2 (empty_page)
              IMPORT_FROM              3 (read_page_header)
              STORE_NAME               3 (read_page_header)
              POP_TOP

  6           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               3 (<code object EmptyPageTests, file "tests/test_page.py", line 6>)
              MAKE_FUNCTION
              LOAD_CONST               4 ('EmptyPageTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR                8 (TestCase)
              CALL                     3
              STORE_NAME               5 (EmptyPageTests)

 19           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object ReadPageHeaderTests, file "tests/test_page.py", line 19>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('ReadPageHeaderTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR                8 (TestCase)
              CALL                     3
              STORE_NAME               6 (ReadPageHeaderTests)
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
```

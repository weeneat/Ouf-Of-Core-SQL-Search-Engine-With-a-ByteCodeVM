# 006 · Cost of creating a page and reading its header

Commit `22a41dd` · CPython 3.14.4 · Linux x86-64 · Intel Core i7-10750H. All six unit tests passed. The timed engine operations use in-memory pages. Disk I/O and the future SQL VM are outside these measurements.

## Measurements

Each entry is the median of nine trial averages, in nanoseconds per operation. Each trial ran 100,000 operations. The last column gives the lowest and highest trial averages. Each case warmed up for 10,000 operations. Trial order was shuffled with seed 513. The timer uses its default cyclic-GC suppression and includes loop overhead. Outputs are discarded, so timings include release and can benefit from allocator reuse. Input fixtures for isolated reads and writes were allocated before timing.

| Operation | Median ns | Range ns |
| --- | ---: | ---: |
| Create empty page | 300.0 | 296.9–308.7 |
| Read empty header | 419.0 | 414.5–425.5 |
| Read one-slot header | 419.8 | 414.5–423.6 |
| Create and read | 758.1 | 747.8–796.6 |
| Allocate zeroed page | 153.7 | 150.5–156.4 |
| Pack existing header | 77.0 | 75.4–79.5 |
| Unpack four fields | 68.8 | 67.7–69.2 |
| Reject short page | 414.3 | 410.2–430.6 |
| Reject overlap | 617.4 | 602.2–630.2 |

The first four rows exercise production functions with valid inputs. The middle three isolate primitive operations. The last two include catching the expected exception in the timing harness. The short page triggers a formatted error before decoding. The overlap reaches decoding, header construction and boundary checks before raising. Timings for individual primitives are separate experiments and their medians need not add up to the end-to-end result.

## Follow the bytes and instructions

**Writer.** On `empty_page(513)`, two comparisons check the ID. CPython folded `2**32` into the constant 4294967296. The next `CALL 1` on the valid path invokes `bytearray(4096)`, allocating zero-initialized storage. `CALL 6` invokes `pack_into(page, 0, 513, 0, 4096, 0)`, overwriting the first 16 bytes in place. `POP_TOP` drops its None return, and `RETURN_VALUE` gives the caller the page. If the ID is negative the first comparison jumps to the error path and skips page allocation.

**Reader.** For built-in bytes and bytearray, `len(page)` reads the stored length. `CALL 1` on `unpack_from` decodes four integers from the 16-byte prefix. `CALL_FUNCTION_EX` supplies those values as positional arguments to the PageHeader constructor. The new named tuple gives source code access to `header.slot_count` and `header.record_start`. In the expression `16 + slot_count * 4`, `BINARY_OP 5 (*)` precedes `BINARY_OP 0 (+)`. The two subsequent comparisons reject a start beyond 4096 or a directory end beyond the record start. There is no iteration over slots. The one-slot fixture ends with a four-byte record; both the slot and record lie outside the prefix examined here. The measured empty-page and one-slot reader ranges overlap.

**Interpreting time.** Raw unpack took 68.8 ns and the full empty-page reader took 419.0 ns. Returning four Python fields in a named tuple and performing validation are additional work. Their individual shares were not measured. Instruction counts alone miss the native work behind an opcode such as `CALL`.

**Memory and scaling.** Let P denote the page size if this design were generalized. Construction returns Θ(P) zeroed storage, with initialization work proportional to P in the usual byte-cost model. With P fixed here, each successful construction produces exactly 4096 payload bytes. Header reading on an existing buffer takes O(1) time and O(1) extra space with respect to P and slot count. It creates a four-item unpacked tuple and a four-field PageHeader; it does not copy the page. Holding N created pages retains 4096 × N payload bytes plus object and container overhead. On this interpreter, `sys.getsizeof` returned 4153 bytes for the bytearray and 80 for the PageHeader. These are shallow object sizes. Peak allocation and process RSS were not measured.

## What the tests add

| Test | Work visible in the disassembly |
| --- | --- |
| Binary layout | Constructs expected bytes from hex, allocates a 4080-byte tail, concatenates it and compares the complete expected and actual pages. |
| ID bounds | Iterates over two valid IDs, slices four bytes and decodes them. Two invalid cases enter exception-checking context managers. |
| Read new page | Constructs a page, decodes it and performs four named-field assertions. |
| Read full page | Builds the independent literal header and slot and concatenates them with 4076 payload bytes before decoding and comparing the tuple. |
| Require exactly one page | Allocates four different input lengths, enters subtest and exception contexts and calls the reader for each. |
| Impossible boundaries | Creates a fresh page per case, encodes two fields, assigns two slices and asserts a decoding error inside a subtest. |

The six tests verify behavior. None of the benchmark table entries includes unittest assertions or fixture construction from a test method.

## Reproduce the timing

Run the following Python from the repository root using the same interpreter (for a script saved elsewhere use `PYTHONPATH=. python3 /path/to/bench.py`). CPU scheduling and operating frequency can change observed timings.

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

## Full Python bytecode

These source-line-numbered listings are the baseline instructions from Python's `dis` module. A warmed CPython interpreter may specialize instructions. Import-time module/class creation and compiler-generated annotation functions are included for completeness. The timings exclude importing. To reproduce, run `python3 -m dis pydb_vm/io_layer/page.py` and `python3 -m dis tests/test_page.py`. Process-specific code object addresses are omitted below.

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

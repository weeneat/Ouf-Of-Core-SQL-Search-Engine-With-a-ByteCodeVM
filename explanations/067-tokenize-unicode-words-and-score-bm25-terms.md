# 067 · Tokenize Unicode words and score BM25 terms

Case-fold runs of Unicode letters and digits. Test repeated terms, punctuation and a hand-computed term score using k1 = 1.2 and b = 0.75. 72 tests passed.

Tokenize a warm string of 64 lowercase ASCII words. The proxy splits whitespace on this input and omits punctuation handling and Unicode case folding. Both allocate the output list.

```sh
python3 -m bench.measure 'Tokenize Unicode words and score BM25 terms' 'from pydb_vm.index.bm25 import tokens
text = "tea coffee tea strong " * 16
assert list(tokens(text)) == text.split()' 'list(tokens(text))' 'text.split()' -n 512 -g 1
```

```text
Tokenize Unicode words and score BM25 terms
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 512 × 1 ops per trial
current: 32856.04 ns/op (range 32330.40–33586.47)
ideal: 2230.31 ns/op (range 2114.52–2300.57)
practical estimate (observed Q1): 32733.81 ns/op
Practical / ideal throughput: 6.8%
Current / practical throughput: 99.6%
```

## Interpreter bytecode for the engine and tests

### pydb_vm/__main__.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Insert or scan one hex-encoded record per line in a heap file.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (argparse)
              STORE_NAME               1 (argparse)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              2 (sys)
              STORE_NAME               2 (sys)

  5           LOAD_SMALL_INT           1
              LOAD_CONST               2 (('append_record', 'scan_records'))
              IMPORT_NAME              3 (io_layer.heap)
              IMPORT_FROM              4 (append_record)
              STORE_NAME               4 (append_record)
              IMPORT_FROM              5 (scan_records)
              STORE_NAME               5 (scan_records)
              POP_TOP

  6           LOAD_SMALL_INT           1
              LOAD_CONST               3 (('open_page_file',))
              IMPORT_NAME              6 (io_layer.pager)
              IMPORT_FROM              7 (open_page_file)
              STORE_NAME               7 (open_page_file)
              POP_TOP

  9           LOAD_CONST               4 (<code object main at 0x4cc7010, file "pydb_vm/__main__.py", line 9>)
              MAKE_FUNCTION
              STORE_NAME               8 (main)

 28           LOAD_NAME                9 (__name__)
              LOAD_CONST               5 ('__main__')
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       10 (to L1)
              NOT_TAKEN

 29           LOAD_NAME                8 (main)
              PUSH_NULL
              CALL                     0
              POP_TOP
              LOAD_CONST               1 (None)
              RETURN_VALUE

 28   L1:     LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object main at 0x4cc7010, file "pydb_vm/__main__.py", line 9>:
   9            RESUME                   0

  10            LOAD_GLOBAL              0 (argparse)
                LOAD_ATTR                2 (ArgumentParser)
                PUSH_NULL
                LOAD_GLOBAL              4 (__doc__)
                LOAD_CONST               0 (('description',))
                CALL_KW                  1
                STORE_FAST               0 (parser)

  11            LOAD_FAST_BORROW         0 (parser)
                LOAD_ATTR                7 (add_argument + NULL|self)
                LOAD_CONST               1 ('operation')
                LOAD_CONST              10 (('insert', 'scan'))
                LOAD_CONST               3 (('choices',))
                CALL_KW                  2
                POP_TOP

  12            LOAD_FAST_BORROW         0 (parser)
                LOAD_ATTR                7 (add_argument + NULL|self)
                LOAD_CONST               4 ('database')
                CALL                     1
                POP_TOP

  13            LOAD_FAST_BORROW         0 (parser)
                LOAD_ATTR                9 (parse_args + NULL|self)
                CALL                     0
                STORE_FAST               1 (args)

  14            LOAD_FAST_BORROW         1 (args)
                LOAD_ATTR               10 (operation)
                LOAD_CONST               2 ('insert')
                COMPARE_OP              72 (==)
                STORE_FAST               2 (writing)

  15            LOAD_GLOBAL             13 (open_page_file + NULL)
                LOAD_FAST_BORROW         1 (args)
                LOAD_ATTR               14 (database)
                LOAD_FAST_BORROW         2 (writing)
                LOAD_CONST               5 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               3 (fd)

  16            LOAD_FAST_BORROW         2 (writing)
                TO_BOOL
                POP_JUMP_IF_FALSE       96 (to L7)
                NOT_TAKEN

  17            LOAD_GLOBAL             17 (enumerate + NULL)
                LOAD_GLOBAL             18 (sys)
                LOAD_ATTR               20 (stdin)
                LOAD_ATTR               22 (buffer)
                LOAD_SMALL_INT           1
                CALL                     2
                GET_ITER
        L2:     FOR_ITER                54 (to L6)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   69 (number, line)

  18    L3:     NOP

  19    L4:     LOAD_GLOBAL             24 (bytes)
                LOAD_ATTR               27 (fromhex + NULL|self)
                LOAD_FAST_BORROW         5 (line)
                LOAD_ATTR               29 (decode + NULL|self)
                LOAD_CONST               6 ('ascii')
                CALL                     1
                CALL                     1
                STORE_FAST               6 (payload)

  22    L5:     LOAD_GLOBAL             35 (append_record + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_FAST_CHECK          6 (payload)
                CALL                     2
                POP_TOP
                JUMP_BACKWARD           56 (to L2)

  17    L6:     END_FOR
                POP_ITER
                JUMP_FORWARD            43 (to L10)

  24    L7:     LOAD_GLOBAL             37 (scan_records + NULL)
                LOAD_FAST_BORROW         3 (fd)
                CALL                     1
                GET_ITER
        L8:     FOR_ITER                28 (to L9)
                STORE_FAST               6 (payload)

  25            LOAD_GLOBAL             39 (print + NULL)
                LOAD_FAST_BORROW         6 (payload)
                LOAD_ATTR               41 (hex + NULL|self)
                CALL                     0
                CALL                     1
                POP_TOP
                JUMP_BACKWARD           30 (to L8)

  24    L9:     END_FOR
                POP_ITER

  15   L10:     LOAD_CONST               9 (None)
                LOAD_CONST               9 (None)
                LOAD_CONST               9 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               9 (None)
                RETURN_VALUE

  --   L11:     PUSH_EXC_INFO

  20            LOAD_GLOBAL             30 (ValueError)
                CHECK_EXC_MATCH
                POP_JUMP_IF_FALSE       25 (to L13)
                NOT_TAKEN
                POP_TOP

  21            LOAD_FAST                0 (parser)
                LOAD_ATTR               33 (error + NULL|self)
                LOAD_CONST               7 ('line ')
                LOAD_FAST                4 (number)
                FORMAT_SIMPLE
                LOAD_CONST               8 (': expected a hexadecimal record')
                BUILD_STRING             3
                CALL                     1
                POP_TOP
       L12:     POP_EXCEPT
                JUMP_BACKWARD_NO_INTERRUPT 104 (to L5)

  20   L13:     RERAISE                  0

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  15   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               9 (None)
                RETURN_VALUE

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L3 -> L15 [2] lasti
  L4 to L5 -> L11 [3]
  L5 to L10 -> L15 [2] lasti
  L11 to L12 -> L14 [4] lasti
  L12 to L13 -> L15 [2] lasti
  L13 to L14 -> L14 [4] lasti
  L14 to L15 -> L15 [2] lasti
  L15 to L17 -> L18 [4] lasti

```

### pydb_vm/buffer/pool.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('OrderedDict',))
              IMPORT_NAME              0 (collections)
              IMPORT_FROM              1 (OrderedDict)
              STORE_NAME               1 (OrderedDict)
              POP_TOP

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('contextmanager',))
              IMPORT_NAME              2 (contextlib)
              IMPORT_FROM              3 (contextmanager)
              STORE_NAME               3 (contextmanager)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('dataclass',))
              IMPORT_NAME              4 (dataclasses)
              IMPORT_FROM              5 (dataclass)
              STORE_NAME               5 (dataclass)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('read_page', 'write_page'))
              IMPORT_NAME              6 (pydb_vm.io_layer.pager)
              IMPORT_FROM              7 (read_page)
              STORE_NAME               7 (read_page)
              IMPORT_FROM              8 (write_page)
              STORE_NAME               8 (write_page)
              POP_TOP

  8           LOAD_NAME                5 (dataclass)

  9           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object Frame at 0x7db29d736bc0, file "pydb_vm/buffer/pool.py", line 8>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('Frame')
              CALL                     2

  8           CALL                     0

  9           STORE_NAME               9 (Frame)

 17           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object BufferPool at 0x7db29d7cb340, file "pydb_vm/buffer/pool.py", line 17>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('BufferPool')
              CALL                     2
              STORE_NAME              10 (BufferPool)
              LOAD_CONST               9 (None)
              RETURN_VALUE

Disassembly of <code object Frame at 0x7db29d736bc0, file "pydb_vm/buffer/pool.py", line 8>:
  --           MAKE_CELL                0 (__classdict__)

   8           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('Frame')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           8
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  11           LOAD_CONST               1 (False)
               STORE_NAME               4 (dirty)

  12           LOAD_SMALL_INT           0
               STORE_NAME               5 (pins)

  13           LOAD_SMALL_INT           0
               STORE_NAME               6 (previous)

  14           LOAD_SMALL_INT           0
               STORE_NAME               7 (latest)

   8           LOAD_FAST_BORROW         0 (__classdict__)
               BUILD_TUPLE              1
               LOAD_CONST               2 (<code object __annotate__ at 0x7db29d7cbdf0, file "pydb_vm/buffer/pool.py", line 8>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_NAME               8 (__annotate_func__)
               LOAD_CONST               3 (())
               STORE_NAME               9 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              10 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d7cbdf0, file "pydb_vm/buffer/pool.py", line 8>:
  --           COPY_FREE_VARS           1

   8           RESUME                   0
               LOAD_FAST_BORROW         0 (format)
               LOAD_SMALL_INT           2
               COMPARE_OP             132 (>)
               POP_JUMP_IF_FALSE        3 (to L1)
               NOT_TAKEN
               LOAD_COMMON_CONSTANT     1 (NotImplementedError)
               RAISE_VARARGS            1
       L1:     BUILD_MAP                0

  10           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (bytearray)
               COPY                     2
               LOAD_CONST               1 ('data')

   8           STORE_SUBSCR

  11           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 1 (bool)
               COPY                     2
               LOAD_CONST               2 ('dirty')

   8           STORE_SUBSCR

  12           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 2 (int)
               COPY                     2
               LOAD_CONST               3 ('pins')

   8           STORE_SUBSCR

  13           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 2 (int)
               COPY                     2
               LOAD_CONST               4 ('previous')

   8           STORE_SUBSCR

  14           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 2 (int)
               COPY                     2
               LOAD_CONST               5 ('latest')

   8           STORE_SUBSCR
               RETURN_VALUE

Disassembly of <code object BufferPool at 0x7db29d7cb340, file "pydb_vm/buffer/pool.py", line 17>:
  --           MAKE_CELL                0 (__classdict__)

  17           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('BufferPool')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          17
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  18           LOAD_CONST              12 ((8192,))
               LOAD_CONST               1 ('before_write')
               LOAD_CONST               2 (None)
               BUILD_MAP                1
               LOAD_CONST               3 (<code object __init__ at 0x7db29d7320d0, file "pydb_vm/buffer/pool.py", line 18>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   2 (kwdefaults)
               SET_FUNCTION_ATTRIBUTE   1 (defaults)
               STORE_NAME               4 (__init__)

  33           LOAD_CONST               4 (<code object _victim at 0x7db29dffe1f0, file "pydb_vm/buffer/pool.py", line 33>)
               MAKE_FUNCTION
               STORE_NAME               5 (_victim)

  48           LOAD_CONST               5 (<code object _flush at 0x4cd6300, file "pydb_vm/buffer/pool.py", line 48>)
               MAKE_FUNCTION
               STORE_NAME               6 (_flush)

  59           LOAD_CONST               6 (<code object flush at 0x7db29d6221f0, file "pydb_vm/buffer/pool.py", line 59>)
               MAKE_FUNCTION
               STORE_NAME               7 (flush)

  64           LOAD_NAME                8 (contextmanager)

  65           LOAD_CONST               7 ('write')
               LOAD_CONST               8 (False)
               LOAD_CONST               9 ('load')
               LOAD_CONST               2 (None)
               BUILD_MAP                2
               LOAD_CONST              10 (<code object pin at 0x4c20ed0, file "pydb_vm/buffer/pool.py", line 64>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   2 (kwdefaults)

  64           CALL                     0

  65           STORE_NAME               9 (pin)
               LOAD_CONST              11 (('before_write', 'capacity', 'clock', 'cold', 'evictions', 'fd', 'frames', 'hits', 'misses', 'peak_frames'))
               STORE_NAME              10 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              11 (__classdictcell__)
               LOAD_CONST               2 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x7db29d7320d0, file "pydb_vm/buffer/pool.py", line 18>:
 18           RESUME                   0

 20           LOAD_GLOBAL              1 (isinstance + NULL)
              LOAD_FAST_BORROW         2 (capacity)
              LOAD_GLOBAL              2 (int)
              CALL                     2
              TO_BOOL
              POP_JUMP_IF_FALSE       18 (to L2)
              NOT_TAKEN
              LOAD_SMALL_INT           1
              LOAD_FAST                2 (capacity)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE        8 (to L1)
              NOT_TAKEN
              LOAD_CONST               1 (8192)
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_TRUE        14 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L2)
      L1:     POP_TOP

 21   L2:     LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               2 ('capacity must be between 1 and 8192 pages')
              CALL                     1
              RAISE_VARARGS            1

 22   L3:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 48 (before_write, self)
              STORE_ATTR               3 (before_write)

 23           LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (fd, self)
              STORE_ATTR               4 (fd)

 24           LOAD_FAST_BORROW_LOAD_FAST_BORROW 32 (capacity, self)
              STORE_ATTR               5 (capacity)

 25           BUILD_MAP                0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               6 (frames)

 26           LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               7 (clock)

 27           LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               8 (hits)

 28           LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               9 (misses)

 29           LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              10 (evictions)

 30           LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              11 (peak_frames)

 31           LOAD_GLOBAL             25 (OrderedDict + NULL)
              CALL                     0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              13 (cold)
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object _victim at 0x7db29dffe1f0, file "pydb_vm/buffer/pool.py", line 33>:
  --           MAKE_CELL                0 (self)

  33           RESUME                   0

  34           LOAD_DEREF               0 (self)
               LOAD_ATTR                0 (cold)
               GET_ITER
       L1:     FOR_ITER                42 (to L3)
               STORE_FAST               1 (key)

  35           LOAD_DEREF               0 (self)
               LOAD_ATTR                2 (frames)
               LOAD_FAST_BORROW         1 (key)
               BINARY_OP               26 ([])
               LOAD_ATTR                4 (pins)
               TO_BOOL
               POP_JUMP_IF_FALSE        3 (to L2)
               NOT_TAKEN
               JUMP_BACKWARD           40 (to L1)

  36   L2:     LOAD_FAST_BORROW         1 (key)
               SWAP                     2
               POP_TOP
               RETURN_VALUE

  34   L3:     END_FOR
               POP_ITER

  37           LOAD_CONST               0 (<code object <genexpr> at 0x7db29d622310, file "pydb_vm/buffer/pool.py", line 37>)
               MAKE_FUNCTION
               LOAD_DEREF               0 (self)
               LOAD_ATTR                2 (frames)
               LOAD_ATTR                7 (items + NULL|self)
               CALL                     0
               GET_ITER
               CALL                     0
               STORE_FAST               2 (unpinned)

  39           LOAD_FAST_BORROW         0 (self)
               BUILD_TUPLE              1
               LOAD_CONST               1 (<code object priority at 0x7db29d602130, file "pydb_vm/buffer/pool.py", line 39>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_FAST               3 (priority)

  43           LOAD_GLOBAL              9 (min + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (unpinned, priority)
               LOAD_CONST               2 (None)
               LOAD_CONST               3 (('key', 'default'))
               CALL_KW                  3
               STORE_FAST               4 (victim)

  44           LOAD_FAST_BORROW         4 (victim)
               POP_JUMP_IF_NOT_NONE    12 (to L4)
               NOT_TAKEN

  45           LOAD_GLOBAL             11 (BufferError + NULL)
               LOAD_CONST               4 ('all buffer frames are pinned')
               CALL                     1
               RAISE_VARARGS            1

  46   L4:     LOAD_FAST_BORROW         4 (victim)
               RETURN_VALUE

Disassembly of <code object <genexpr> at 0x7db29d622310, file "pydb_vm/buffer/pool.py", line 37>:
  37           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                28 (to L5)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   18 (key, frame)
               LOAD_FAST_BORROW         2 (frame)
               LOAD_ATTR                0 (pins)
               LOAD_SMALL_INT           0
               COMPARE_OP              88 (bool(==))
       L3:     POP_JUMP_IF_TRUE         3 (to L4)
               NOT_TAKEN
               JUMP_BACKWARD           24 (to L2)
       L4:     LOAD_FAST_BORROW         1 (key)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           30 (to L2)
       L5:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L6:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L3 -> L6 [0] lasti
  L4 to L6 -> L6 [0] lasti

Disassembly of <code object priority at 0x7db29d602130, file "pydb_vm/buffer/pool.py", line 39>:
  --           COPY_FREE_VARS           1

  39           RESUME                   0

  40           LOAD_DEREF               2 (self)
               LOAD_ATTR                0 (frames)
               LOAD_FAST_BORROW         0 (key)
               BINARY_OP               26 ([])
               STORE_FAST               1 (frame)

  41           LOAD_FAST_BORROW         1 (frame)
               LOAD_ATTR                2 (previous)
               LOAD_SMALL_INT           0
               COMPARE_OP             103 (!=)
               LOAD_FAST_BORROW         1 (frame)
               LOAD_ATTR                2 (previous)
               COPY                     1
               TO_BOOL
               POP_JUMP_IF_TRUE        13 (to L1)
               NOT_TAKEN
               POP_TOP
               LOAD_FAST_BORROW         1 (frame)
               LOAD_ATTR                4 (latest)
       L1:     BUILD_TUPLE              2
               RETURN_VALUE

Disassembly of <code object _flush at 0x4cd6300, file "pydb_vm/buffer/pool.py", line 48>:
  48           RESUME                   0

  49           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (frames)
               LOAD_FAST_BORROW         1 (page_id)
               BINARY_OP               26 ([])
               STORE_FAST               2 (frame)

  50           LOAD_FAST_BORROW         2 (frame)
               LOAD_ATTR                2 (dirty)
               TO_BOOL
               POP_JUMP_IF_FALSE      154 (to L5)
               NOT_TAKEN

  51           LOAD_FAST_BORROW         2 (frame)
               LOAD_ATTR                4 (pins)
               TO_BOOL
               POP_JUMP_IF_FALSE       12 (to L1)
               NOT_TAKEN

  52           LOAD_GLOBAL              7 (BufferError + NULL)
               LOAD_CONST               0 ('cannot flush a pinned dirty page')
               CALL                     1
               RAISE_VARARGS            1

  53   L1:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                8 (before_write)
               POP_JUMP_IF_NONE        70 (to L4)
               NOT_TAKEN

  54           LOAD_GLOBAL             11 (memoryview + NULL)
               LOAD_FAST_BORROW         2 (frame)
               LOAD_ATTR               12 (data)
               CALL                     1
               LOAD_ATTR               15 (toreadonly + NULL|self)
               CALL                     0
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L2:     STORE_FAST               3 (image)

  55           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                9 (before_write + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 19 (page_id, image)
               CALL                     2
               POP_TOP

  54   L3:     LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               CALL                     3
               POP_TOP

  56   L4:     LOAD_GLOBAL             17 (write_page + NULL)
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               18 (fd)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page_id, frame)
               LOAD_ATTR               12 (data)
               CALL                     3
               POP_TOP

  57           LOAD_CONST               2 (False)
               LOAD_FAST_BORROW         2 (frame)
               STORE_ATTR               1 (dirty)
               LOAD_CONST               1 (None)
               RETURN_VALUE

  50   L5:     LOAD_CONST               1 (None)
               RETURN_VALUE

  54   L6:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L7)
               NOT_TAKEN
               RERAISE                  2
       L7:     POP_TOP
       L8:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               JUMP_BACKWARD_NO_INTERRUPT 59 (to L4)

  --   L9:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L2 to L3 -> L6 [2] lasti
  L6 to L8 -> L9 [4] lasti

Disassembly of <code object flush at 0x7db29d6221f0, file "pydb_vm/buffer/pool.py", line 59>:
 59           RESUME                   0

 61           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (frames)
              GET_ITER
      L1:     FOR_ITER                20 (to L2)
              STORE_FAST               1 (page_id)

 62           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (_flush + NULL|self)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              POP_TOP
              JUMP_BACKWARD           22 (to L1)

 61   L2:     END_FOR
              POP_ITER
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object pin at 0x4c20ed0, file "pydb_vm/buffer/pool.py", line 64>:
  64            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  67            LOAD_FAST_BORROW         3 (load)
                POP_JUMP_IF_NONE        20 (to L4)
                NOT_TAKEN
                LOAD_FAST_BORROW         2 (write)
                TO_BOOL
                POP_JUMP_IF_FALSE       12 (to L4)
        L2:     NOT_TAKEN

  68    L3:     LOAD_GLOBAL              1 (ValueError + NULL)
                LOAD_CONST               2 ('custom page sources are read-only')
                CALL                     1
                RAISE_VARARGS            1

  69    L4:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (page_id, self)
                LOAD_ATTR                2 (frames)
                CONTAINS_OP              1 (not in)
                EXTENDED_ARG             1
                POP_JUMP_IF_FALSE      287 (to L10)
                NOT_TAKEN

  70            LOAD_GLOBAL              5 (len + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                2 (frames)
                CALL                     1
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                6 (capacity)
                COMPARE_OP              88 (bool(==))
                POP_JUMP_IF_FALSE       17 (to L5)
                NOT_TAKEN
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (_victim + NULL|self)
                CALL                     0
                JUMP_FORWARD             1 (to L6)
        L5:     LOAD_CONST               1 (None)
        L6:     STORE_FAST               4 (victim)

  71            LOAD_FAST_BORROW         3 (load)
                POP_JUMP_IF_NOT_NONE    23 (to L7)
                NOT_TAKEN
                LOAD_GLOBAL             11 (read_page + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               12 (fd)
                LOAD_FAST_BORROW         1 (page_id)
                CALL                     2
                JUMP_FORWARD             7 (to L8)
        L7:     LOAD_FAST_BORROW         3 (load)
                PUSH_NULL
                LOAD_FAST_BORROW         1 (page_id)
                CALL                     1
        L8:     STORE_FAST               5 (incoming)

  72            LOAD_FAST_BORROW         4 (victim)
                POP_JUMP_IF_NONE        84 (to L9)
                NOT_TAKEN

  73            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (_flush + NULL|self)
                LOAD_FAST_BORROW         4 (victim)
                CALL                     1
                POP_TOP

  74            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               16 (cold)
                LOAD_ATTR               19 (pop + NULL|self)
                LOAD_FAST_BORROW         4 (victim)
                LOAD_CONST               1 (None)
                CALL                     2
                POP_TOP

  75            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                2 (frames)
                LOAD_FAST_BORROW         4 (victim)
                DELETE_SUBSCR

  76            LOAD_FAST_BORROW         0 (self)
                COPY                     1
                LOAD_ATTR               20 (evictions)
                LOAD_SMALL_INT           1
                BINARY_OP               13 (+=)
                SWAP                     2
                STORE_ATTR              10 (evictions)

  77    L9:     LOAD_GLOBAL             23 (Frame + NULL)
                LOAD_FAST_BORROW         5 (incoming)
                CALL                     1
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                2 (frames)
                LOAD_FAST_BORROW         1 (page_id)
                STORE_SUBSCR

  78            LOAD_CONST               1 (None)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               16 (cold)
                LOAD_FAST_BORROW         1 (page_id)
                STORE_SUBSCR

  79            LOAD_FAST_BORROW         0 (self)
                COPY                     1
                LOAD_ATTR               24 (misses)
                LOAD_SMALL_INT           1
                BINARY_OP               13 (+=)
                SWAP                     2
                STORE_ATTR              12 (misses)

  80            LOAD_GLOBAL             27 (max + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               28 (peak_frames)
                LOAD_GLOBAL              5 (len + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                2 (frames)
                CALL                     1
                CALL                     2
                LOAD_FAST_BORROW         0 (self)
                STORE_ATTR              14 (peak_frames)
                JUMP_FORWARD            53 (to L11)

  82   L10:     LOAD_FAST_BORROW         0 (self)
                COPY                     1
                LOAD_ATTR               30 (hits)
                LOAD_SMALL_INT           1
                BINARY_OP               13 (+=)
                SWAP                     2
                STORE_ATTR              15 (hits)

  83            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               16 (cold)
                LOAD_ATTR               19 (pop + NULL|self)
                LOAD_FAST_BORROW         1 (page_id)
                LOAD_CONST               1 (None)
                CALL                     2
                POP_TOP

  84   L11:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                2 (frames)
                LOAD_FAST_BORROW         1 (page_id)
                BINARY_OP               26 ([])
                STORE_FAST               6 (frame)

  85            LOAD_FAST_BORROW         0 (self)
                COPY                     1
                LOAD_ATTR               32 (clock)
                LOAD_SMALL_INT           1
                BINARY_OP               13 (+=)
                SWAP                     2
                STORE_ATTR              16 (clock)

  86            LOAD_FAST_BORROW         6 (frame)
                LOAD_ATTR               34 (latest)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               32 (clock)
                SWAP                     2
                LOAD_FAST_BORROW         6 (frame)
                STORE_ATTR              18 (previous)
                LOAD_FAST_BORROW         6 (frame)
                STORE_ATTR              17 (latest)

  87            LOAD_FAST_BORROW         6 (frame)
                COPY                     1
                LOAD_ATTR               38 (pins)
                LOAD_SMALL_INT           1
                BINARY_OP               13 (+=)
                SWAP                     2
                STORE_ATTR              19 (pins)

  88   L12:     NOP

  89   L13:     LOAD_FAST_BORROW         2 (write)
                TO_BOOL
                POP_JUMP_IF_FALSE        8 (to L14)
                NOT_TAKEN

  90            LOAD_CONST               3 (True)
                LOAD_FAST_BORROW         6 (frame)
                STORE_ATTR              20 (dirty)

  91   L14:     LOAD_GLOBAL             43 (memoryview + NULL)
                LOAD_FAST_BORROW         6 (frame)
                LOAD_ATTR               44 (data)
                CALL                     1
                STORE_FAST               7 (view)

  92            LOAD_FAST_BORROW         2 (write)
                TO_BOOL
                POP_JUMP_IF_FALSE        3 (to L15)
                NOT_TAKEN
                LOAD_FAST                7 (view)
                JUMP_FORWARD            15 (to L16)
       L15:     LOAD_FAST_BORROW         7 (view)
                LOAD_ATTR               47 (toreadonly + NULL|self)
                CALL                     0
       L16:     COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L17:     STORE_FAST               8 (borrowed)

  93            LOAD_FAST_BORROW         8 (borrowed)
                YIELD_VALUE              0
                RESUME                   1
                POP_TOP

  92   L18:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  95   L19:     LOAD_FAST_BORROW         6 (frame)
                COPY                     1
                LOAD_ATTR               38 (pins)
                LOAD_SMALL_INT           1
                BINARY_OP               23 (-=)
                SWAP                     2
                STORE_ATTR              19 (pins)
                LOAD_CONST               1 (None)
                RETURN_VALUE

  92   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 43 (to L19)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L24:     PUSH_EXC_INFO

  95            LOAD_FAST                6 (frame)
                COPY                     1
                LOAD_ATTR               38 (pins)
                LOAD_SMALL_INT           1
                BINARY_OP               23 (-=)
                SWAP                     2
                STORE_ATTR              19 (pins)
                RERAISE                  0

  --   L25:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L26:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L26 [0] lasti
  L3 to L12 -> L26 [0] lasti
  L13 to L17 -> L24 [0]
  L17 to L18 -> L20 [2] lasti
  L18 to L19 -> L24 [0]
  L19 to L20 -> L26 [0] lasti
  L20 to L22 -> L23 [4] lasti
  L22 to L24 -> L24 [0]
  L24 to L25 -> L25 [1] lasti
  L25 to L26 -> L26 [0] lasti

```

### pydb_vm/database.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('A file-backed database with WAL snapshots and one writer.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('contextmanager',))
              IMPORT_NAME              1 (contextlib)
              IMPORT_FROM              2 (contextmanager)
              STORE_NAME               2 (contextmanager)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              3 (fcntl)
              STORE_NAME               3 (fcntl)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              4 (os)
              STORE_NAME               4 (os)

  5           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('Path',))
              IMPORT_NAME              5 (pathlib)
              IMPORT_FROM              6 (Path)
              STORE_NAME               6 (Path)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('TemporaryFile',))
              IMPORT_NAME              7 (tempfile)
              IMPORT_FROM              8 (TemporaryFile)
              STORE_NAME               8 (TemporaryFile)
              POP_TOP

  8           LOAD_SMALL_INT           1
              LOAD_CONST               5 (('BufferPool',))
              IMPORT_NAME              9 (buffer.pool)
              IMPORT_FROM             10 (BufferPool)
              STORE_NAME              10 (BufferPool)
              POP_TOP

  9           LOAD_SMALL_INT           1
              LOAD_CONST               6 (('Snapshot', 'Transaction'))
              IMPORT_NAME             11 (io_layer.snapshot)
              IMPORT_FROM             12 (Snapshot)
              STORE_NAME              12 (Snapshot)
              IMPORT_FROM             13 (Transaction)
              STORE_NAME              13 (Transaction)
              POP_TOP

 10           LOAD_SMALL_INT           1
              LOAD_CONST               7 (('checkpoint', 'open_wal'))
              IMPORT_NAME             14 (io_layer.wal)
              IMPORT_FROM             15 (checkpoint)
              STORE_NAME              15 (checkpoint)
              IMPORT_FROM             16 (open_wal)
              STORE_NAME              16 (open_wal)
              POP_TOP

 13           LOAD_NAME                2 (contextmanager)

 14           LOAD_CONST               8 (<code object _lock at 0x7db29d70aa30, file "pydb_vm/database.py", line 13>)
              MAKE_FUNCTION

 13           CALL                     0

 14           STORE_NAME              17 (_lock)

 22           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               9 (<code object Database at 0x7db29d7fd6b0, file "pydb_vm/database.py", line 22>)
              MAKE_FUNCTION
              LOAD_CONST              10 ('Database')
              CALL                     2
              STORE_NAME              18 (Database)
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object _lock at 0x7db29d70aa30, file "pydb_vm/database.py", line 13>:
  13           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  15           LOAD_GLOBAL              0 (fcntl)
               LOAD_ATTR                2 (flock)
               PUSH_NULL
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (file, mode)
               CALL                     2
               POP_TOP

  16   L2:     NOP

  17   L3:     LOAD_CONST               0 (None)
               YIELD_VALUE              0
               RESUME                   1
               POP_TOP

  19   L4:     LOAD_GLOBAL              0 (fcntl)
               LOAD_ATTR                2 (flock)
               PUSH_NULL
               LOAD_FAST_BORROW         0 (file)
               LOAD_GLOBAL              0 (fcntl)
               LOAD_ATTR                4 (LOCK_UN)
               CALL                     2
               POP_TOP
               LOAD_CONST               0 (None)
               RETURN_VALUE

  --   L5:     PUSH_EXC_INFO

  19           LOAD_GLOBAL              0 (fcntl)
               LOAD_ATTR                2 (flock)
               PUSH_NULL
               LOAD_FAST                0 (file)
               LOAD_GLOBAL              0 (fcntl)
               LOAD_ATTR                4 (LOCK_UN)
               CALL                     2
               POP_TOP
               RERAISE                  0

  --   L6:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
       L7:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L7 [0] lasti
  L3 to L4 -> L5 [0]
  L4 to L5 -> L7 [0] lasti
  L5 to L6 -> L6 [1] lasti
  L6 to L7 -> L7 [0] lasti

Disassembly of <code object Database at 0x7db29d7fd6b0, file "pydb_vm/database.py", line 22>:
  --           MAKE_CELL                0 (__classdict__)

  22           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('Database')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          22
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  23           LOAD_CONST               1 ('pool_capacity')
               LOAD_CONST               2 (8192)
               BUILD_MAP                1
               LOAD_CONST               3 (<code object __init__ at 0x7db29d64e420, file "pydb_vm/database.py", line 23>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   2 (kwdefaults)
               STORE_NAME               4 (__init__)

  28           LOAD_NAME                5 (contextmanager)

  29           LOAD_CONST               4 (<code object _view at 0x4cd6300, file "pydb_vm/database.py", line 28>)
               MAKE_FUNCTION

  28           CALL                     0

  29           STORE_NAME               6 (_view)

  35           LOAD_NAME                5 (contextmanager)

  36           LOAD_CONST               5 (<code object snapshot at 0x4ca4fb0, file "pydb_vm/database.py", line 35>)
               MAKE_FUNCTION

  35           CALL                     0

  36           STORE_NAME               7 (snapshot)

  45           LOAD_NAME                5 (contextmanager)

  46           LOAD_CONST               6 (<code object transaction at 0x4bd77d0, file "pydb_vm/database.py", line 45>)
               MAKE_FUNCTION

  45           CALL                     0

  46           STORE_NAME               8 (transaction)

  60           LOAD_CONST               7 (<code object checkpoint at 0x4c14a60, file "pydb_vm/database.py", line 60>)
               MAKE_FUNCTION
               STORE_NAME               9 (checkpoint)
               LOAD_CONST               8 (('log', 'path', 'pool'))
               STORE_NAME              10 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              11 (__classdictcell__)
               LOAD_CONST               9 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x7db29d64e420, file "pydb_vm/database.py", line 23>:
 23           RESUME                   0

 24           LOAD_GLOBAL              1 (BufferPool + NULL)
              LOAD_CONST               0 (None)
              LOAD_FAST_BORROW         2 (pool_capacity)
              CALL                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (pool)

 25           LOAD_GLOBAL              5 (Path + NULL)
              LOAD_FAST_BORROW         1 (path)
              CALL                     1
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               3 (path)

 26           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                6 (path)
              LOAD_ATTR                9 (with_name + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                6 (path)
              LOAD_ATTR               10 (name)
              LOAD_CONST               1 ('.wal')
              BINARY_OP                0 (+)
              CALL                     1
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               6 (log)
              LOAD_CONST               0 (None)
              RETURN_VALUE

Disassembly of <code object _view at 0x4cd6300, file "pydb_vm/database.py", line 28>:
  28            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  30            LOAD_GLOBAL              1 (_lock + NULL)
                LOAD_FAST_BORROW         2 (wal)
                LOAD_GLOBAL              2 (fcntl)
                LOAD_ATTR                4 (LOCK_SH)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  31            LOAD_GLOBAL              6 (os)
                LOAD_ATTR                8 (fstat)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (wal)
                CALL                     1
                LOAD_ATTR               10 (st_size)
                STORE_FAST               3 (limit)

  30    L3:     LOAD_CONST               0 (None)
                LOAD_CONST               0 (None)
                LOAD_CONST               0 (None)
                CALL                     3
                POP_TOP

  32    L4:     LOAD_GLOBAL             13 (TemporaryFile + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               14 (path)
                LOAD_ATTR               16 (parent)
                LOAD_CONST               1 (('dir',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               4 (index)

  33            LOAD_GLOBAL             19 (Snapshot + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (db, wal)
                LOAD_FAST_BORROW         4 (index)
                LOAD_ATTR               21 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_CHECK          3 (limit)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               22 (pool)
                CALL                     5
                YIELD_VALUE              0
                RESUME                   1
                POP_TOP

  32    L6:     LOAD_CONST               0 (None)
                LOAD_CONST               0 (None)
                LOAD_CONST               0 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               0 (None)
                RETURN_VALUE

  30    L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 107 (to L4)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  32   L11:     PUSH_EXC_INFO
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
                LOAD_CONST               0 (None)
                RETURN_VALUE

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L15:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L15 [0] lasti
  L2 to L3 -> L7 [2] lasti
  L3 to L5 -> L15 [0] lasti
  L5 to L6 -> L11 [2] lasti
  L6 to L7 -> L15 [0] lasti
  L7 to L9 -> L10 [4] lasti
  L9 to L11 -> L15 [0] lasti
  L11 to L13 -> L14 [4] lasti
  L13 to L15 -> L15 [0] lasti

Disassembly of <code object snapshot at 0x4ca4fb0, file "pydb_vm/database.py", line 35>:
  35            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  37            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (path)
                LOAD_ATTR                3 (open + NULL|self)
                LOAD_CONST               0 ('rb')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               1 (db)
                LOAD_GLOBAL              5 (_lock + NULL)
                LOAD_FAST_BORROW         1 (db)
                LOAD_GLOBAL              6 (fcntl)
                LOAD_ATTR                8 (LOCK_SH)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  38    L4:     NOP

  39    L5:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               10 (log)
                LOAD_ATTR                3 (open + NULL|self)
                LOAD_CONST               0 ('rb')
                CALL                     1
                STORE_FAST               2 (log)

  42    L6:     LOAD_FAST                2 (log)
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     POP_TOP
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               19 (_view + NULL|self)
                LOAD_FAST_BORROW         1 (db)
                LOAD_ATTR               21 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         2 (log)
                LOAD_ATTR               21 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     STORE_FAST               3 (view)

  43            LOAD_FAST_BORROW         3 (view)
                YIELD_VALUE              0
                RESUME                   1
                POP_TOP

  42    L9:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
       L10:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  37   L11:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
       L12:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L13:     PUSH_EXC_INFO

  40            LOAD_GLOBAL             12 (FileNotFoundError)
                CHECK_EXC_MATCH
                POP_JUMP_IF_FALSE       36 (to L15)
                NOT_TAKEN
                POP_TOP

  41            LOAD_GLOBAL             15 (TemporaryFile + NULL)
                LOAD_FAST                0 (self)
                LOAD_ATTR                0 (path)
                LOAD_ATTR               16 (parent)
                LOAD_CONST               1 (('dir',))
                CALL_KW                  1
                STORE_FAST               2 (log)
       L14:     POP_EXCEPT
                JUMP_BACKWARD_NO_INTERRUPT 149 (to L6)

  40   L15:     RERAISE                  0

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  42   L17:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L18)
                NOT_TAKEN
                RERAISE                  2
       L18:     POP_TOP
       L19:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 91 (to L10)

  --   L20:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  42   L21:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L22)
                NOT_TAKEN
                RERAISE                  2
       L22:     POP_TOP
       L23:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 102 (to L11)

  --   L24:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  37   L25:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L26)
                NOT_TAKEN
                RERAISE                  2
       L26:     POP_TOP
       L27:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 113 (to L12)

  --   L28:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  37   L29:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L30)
                NOT_TAKEN
                RERAISE                  2
       L30:     POP_TOP
       L31:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L32:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L33:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L33 [0] lasti
  L2 to L3 -> L29 [2] lasti
  L3 to L4 -> L25 [4] lasti
  L5 to L6 -> L13 [4]
  L6 to L7 -> L25 [4] lasti
  L7 to L8 -> L21 [6] lasti
  L8 to L9 -> L17 [8] lasti
  L9 to L10 -> L21 [6] lasti
  L10 to L11 -> L25 [4] lasti
  L11 to L12 -> L29 [2] lasti
  L12 to L13 -> L33 [0] lasti
  L13 to L14 -> L16 [5] lasti
  L14 to L15 -> L25 [4] lasti
  L15 to L16 -> L16 [5] lasti
  L16 to L17 -> L25 [4] lasti
  L17 to L19 -> L20 [10] lasti
  L19 to L21 -> L21 [6] lasti
  L21 to L23 -> L24 [8] lasti
  L23 to L25 -> L25 [4] lasti
  L25 to L27 -> L28 [6] lasti
  L27 to L29 -> L29 [2] lasti
  L29 to L31 -> L32 [4] lasti
  L31 to L33 -> L33 [0] lasti

Disassembly of <code object transaction at 0x4bd77d0, file "pydb_vm/database.py", line 45>:
  45            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  48            LOAD_GLOBAL              0 (os)
                LOAD_ATTR                2 (open)
                PUSH_NULL
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                4 (path)
                LOAD_GLOBAL              0 (os)
                LOAD_ATTR                6 (O_RDWR)
                LOAD_GLOBAL              0 (os)
                LOAD_ATTR                8 (O_CREAT)
                BINARY_OP                7 (|)
                LOAD_CONST               1 (384)
                CALL                     3
                STORE_FAST               1 (fd)

  49            LOAD_GLOBAL              0 (os)
                LOAD_ATTR               10 (fdopen)
                PUSH_NULL
                LOAD_FAST_BORROW         1 (fd)
                LOAD_CONST               2 ('r+b')
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (db)
                LOAD_GLOBAL             13 (_lock + NULL)
                LOAD_FAST_BORROW         2 (db)
                LOAD_GLOBAL             14 (fcntl)
                LOAD_ATTR               16 (LOCK_SH)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  50            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                4 (path)
                LOAD_ATTR               19 (with_name + NULL|self)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                4 (path)
                LOAD_ATTR               20 (name)
                LOAD_CONST               3 ('.writer')
                BINARY_OP                0 (+)
                CALL                     1
                STORE_FAST               3 (mutex)

  51            LOAD_FAST_BORROW         3 (mutex)
                LOAD_ATTR                3 (open + NULL|self)
                LOAD_CONST               4 ('a+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     STORE_FAST               4 (writer_lock)
                LOAD_GLOBAL             13 (_lock + NULL)
                LOAD_FAST_BORROW         4 (writer_lock)
                LOAD_GLOBAL             14 (fcntl)
                LOAD_ATTR               22 (LOCK_EX)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP

  52            LOAD_GLOBAL             25 (open_wal + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               26 (log)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     STORE_FAST_LOAD_FAST    80 (writer, self)
                LOAD_ATTR               29 (_view + NULL|self)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 21 (fd, writer)
                LOAD_ATTR               30 (fd)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     STORE_FAST               6 (base)

  53            LOAD_GLOBAL             33 (TemporaryFile + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                4 (path)
                LOAD_ATTR               34 (parent)
                LOAD_CONST               5 (('dir',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     STORE_FAST               7 (stage)
                LOAD_GLOBAL             33 (TemporaryFile + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                4 (path)
                LOAD_ATTR               34 (parent)
                LOAD_CONST               5 (('dir',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L9:     STORE_FAST               8 (index)

  54            LOAD_GLOBAL             37 (Transaction + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 103 (base, stage)
                LOAD_ATTR               39 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         8 (index)
                LOAD_ATTR               39 (fileno + NULL|self)
                CALL                     0
                CALL                     3
                STORE_FAST               9 (tx)

  55            LOAD_FAST_BORROW         9 (tx)
                YIELD_VALUE              0
                RESUME                   1
                POP_TOP

  56            LOAD_FAST_BORROW         9 (tx)
                LOAD_ATTR               40 (end)
                TO_BOOL
                POP_JUMP_IF_TRUE        19 (to L11)
                NOT_TAKEN
                LOAD_FAST_BORROW         9 (tx)
                LOAD_ATTR               42 (failed)
                TO_BOOL
                POP_JUMP_IF_FALSE       85 (to L14)
       L10:     NOT_TAKEN

  57   L11:     LOAD_GLOBAL             13 (_lock + NULL)
                LOAD_FAST_BORROW         5 (writer)
                LOAD_ATTR               30 (fd)
                LOAD_GLOBAL             14 (fcntl)
                LOAD_ATTR               22 (LOCK_EX)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L12:     POP_TOP

  58            LOAD_FAST_BORROW         5 (writer)
                LOAD_ATTR               45 (commit + NULL|self)
                LOAD_FAST_BORROW         9 (tx)
                LOAD_ATTR               47 (images + NULL|self)
                CALL                     0
                CALL                     1
                POP_TOP

  57   L13:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  53   L14:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
       L15:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  52   L16:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
       L17:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  51   L18:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
       L19:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  49   L20:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
       L21:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               6 (None)
                RETURN_VALUE

  57   L22:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L23)
                NOT_TAKEN
                RERAISE                  2
       L23:     POP_TOP
       L24:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 82 (to L14)

  --   L25:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  53   L26:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L27)
                NOT_TAKEN
                RERAISE                  2
       L27:     POP_TOP
       L28:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 93 (to L15)

  --   L29:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  53   L30:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L31)
                NOT_TAKEN
                RERAISE                  2
       L31:     POP_TOP
       L32:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 104 (to L16)

  --   L33:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  52   L34:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L35)
                NOT_TAKEN
                RERAISE                  2
       L35:     POP_TOP
       L36:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 115 (to L17)

  --   L37:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  52   L38:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L39)
                NOT_TAKEN
                RERAISE                  2
       L39:     POP_TOP
       L40:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 126 (to L18)

  --   L41:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  51   L42:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L43)
                NOT_TAKEN
                RERAISE                  2
       L43:     POP_TOP
       L44:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 137 (to L19)

  --   L45:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  51   L46:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L47)
                NOT_TAKEN
                RERAISE                  2
       L47:     POP_TOP
       L48:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 148 (to L20)

  --   L49:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  49   L50:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L51)
                NOT_TAKEN
                RERAISE                  2
       L51:     POP_TOP
       L52:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 159 (to L21)

  --   L53:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  49   L54:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L55)
                NOT_TAKEN
                RERAISE                  2
       L55:     POP_TOP
       L56:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               6 (None)
                RETURN_VALUE

  --   L57:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L58:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L58 [0] lasti
  L2 to L3 -> L54 [2] lasti
  L3 to L4 -> L50 [4] lasti
  L4 to L5 -> L46 [6] lasti
  L5 to L6 -> L42 [8] lasti
  L6 to L7 -> L38 [10] lasti
  L7 to L8 -> L34 [12] lasti
  L8 to L9 -> L30 [14] lasti
  L9 to L10 -> L26 [16] lasti
  L11 to L12 -> L26 [16] lasti
  L12 to L13 -> L22 [18] lasti
  L13 to L14 -> L26 [16] lasti
  L14 to L15 -> L30 [14] lasti
  L15 to L16 -> L34 [12] lasti
  L16 to L17 -> L38 [10] lasti
  L17 to L18 -> L42 [8] lasti
  L18 to L19 -> L46 [6] lasti
  L19 to L20 -> L50 [4] lasti
  L20 to L21 -> L54 [2] lasti
  L21 to L22 -> L58 [0] lasti
  L22 to L24 -> L25 [20] lasti
  L24 to L26 -> L26 [16] lasti
  L26 to L28 -> L29 [18] lasti
  L28 to L30 -> L30 [14] lasti
  L30 to L32 -> L33 [16] lasti
  L32 to L34 -> L34 [12] lasti
  L34 to L36 -> L37 [14] lasti
  L36 to L38 -> L38 [10] lasti
  L38 to L40 -> L41 [12] lasti
  L40 to L42 -> L42 [8] lasti
  L42 to L44 -> L45 [10] lasti
  L44 to L46 -> L46 [6] lasti
  L46 to L48 -> L49 [8] lasti
  L48 to L50 -> L50 [4] lasti
  L50 to L52 -> L53 [6] lasti
  L52 to L54 -> L54 [2] lasti
  L54 to L56 -> L57 [4] lasti
  L56 to L58 -> L58 [0] lasti

Disassembly of <code object checkpoint at 0x4c14a60, file "pydb_vm/database.py", line 60>:
  60            RESUME                   0

  62            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (path)
                LOAD_ATTR                3 (open + NULL|self)
                LOAD_CONST               1 ('r+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (db)
                LOAD_GLOBAL              5 (_lock + NULL)
                LOAD_FAST_BORROW         1 (db)
                LOAD_GLOBAL              6 (fcntl)
                LOAD_ATTR                8 (LOCK_EX)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  63            LOAD_GLOBAL             11 (checkpoint + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               12 (log)
                LOAD_FAST_BORROW         1 (db)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                CALL                     2

  62    L3:     SWAP                     3
                SWAP                     2
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
        L4:     SWAP                     3
                SWAP                     2
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                RETURN_VALUE
        L5:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L6)
                NOT_TAKEN
                RERAISE                  2
        L6:     POP_TOP
        L7:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L9)

  --    L8:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  62    L9:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE
       L10:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L11)
                NOT_TAKEN
                RERAISE                  2
       L11:     POP_TOP
       L12:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L13:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L10 [2] lasti
  L2 to L3 -> L5 [4] lasti
  L3 to L4 -> L10 [2] lasti
  L5 to L7 -> L8 [6] lasti
  L7 to L9 -> L10 [2] lasti
  L10 to L12 -> L13 [4] lasti

```

### pydb_vm/index/bm25.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ("Unicode word tokens and Okapi BM25 with Robertson's positive IDF.")
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (math)
              STORE_NAME               1 (math)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              2 (re)
              STORE_NAME               2 (re)

  5           LOAD_NAME                2 (re)
              LOAD_ATTR                6 (compile)
              PUSH_NULL
              LOAD_CONST               2 ('[^\\W_]+')
              CALL                     1
              STORE_NAME               4 (WORDS)

  8           LOAD_CONST               3 (<code object tokens at 0x7db29d602130, file "pydb_vm/index/bm25.py", line 8>)
              MAKE_FUNCTION
              STORE_NAME               5 (tokens)

 14           LOAD_CONST               4 (<code object inverse_frequency at 0x7db29d7fd6b0, file "pydb_vm/index/bm25.py", line 14>)
              MAKE_FUNCTION
              STORE_NAME               6 (inverse_frequency)

 18           LOAD_CONST               5 (<code object bm25 at 0x7db29d660810, file "pydb_vm/index/bm25.py", line 18>)
              MAKE_FUNCTION
              STORE_NAME               7 (bm25)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object tokens at 0x7db29d602130, file "pydb_vm/index/bm25.py", line 8>:
   8           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  10           LOAD_GLOBAL              0 (WORDS)
               LOAD_ATTR                3 (finditer + NULL|self)
               LOAD_FAST_BORROW         0 (text)
               CALL                     1
               GET_ITER
       L2:     FOR_ITER                35 (to L3)
               STORE_FAST               1 (match)

  11           LOAD_FAST_BORROW         1 (match)
               LOAD_ATTR                5 (group + NULL|self)
               CALL                     0
               LOAD_ATTR                7 (casefold + NULL|self)
               CALL                     0
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           37 (to L2)

  10   L3:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L4:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L4 -> L4 [0] lasti

Disassembly of <code object inverse_frequency at 0x7db29d7fd6b0, file "pydb_vm/index/bm25.py", line 14>:
 14           RESUME                   0

 15           LOAD_GLOBAL              0 (math)
              LOAD_ATTR                2 (log1p)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (documents, frequency)
              BINARY_OP               10 (-)
              LOAD_CONST               0 (0.5)
              BINARY_OP                0 (+)
              LOAD_FAST_BORROW         1 (frequency)
              LOAD_CONST               0 (0.5)
              BINARY_OP                0 (+)
              BINARY_OP               11 (/)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object bm25 at 0x7db29d660810, file "pydb_vm/index/bm25.py", line 18>:
 18           RESUME                   0

 20           LOAD_FAST_BORROW_LOAD_FAST_BORROW 48 (idf, tf)
              BINARY_OP                5 (*)
              LOAD_CONST               1 (2.2)
              BINARY_OP                5 (*)
              LOAD_FAST_BORROW         0 (tf)
              LOAD_CONST               2 (1.2)
              LOAD_CONST               3 (0.25)
              LOAD_CONST               4 (0.75)
              LOAD_FAST_BORROW         1 (length)
              BINARY_OP                5 (*)
              LOAD_FAST_BORROW         2 (average)
              BINARY_OP               11 (/)
              BINARY_OP                0 (+)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              BINARY_OP               11 (/)
              RETURN_VALUE

```

### pydb_vm/index/btree.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('A page-backed B+ tree. Keep its metadata page ID in the database catalog.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('bisect_left', 'bisect_right'))
              IMPORT_NAME              1 (bisect)
              IMPORT_FROM              2 (bisect_left)
              STORE_NAME               2 (bisect_left)
              IMPORT_FROM              3 (bisect_right)
              STORE_NAME               3 (bisect_right)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('Struct',))
              IMPORT_NAME              4 (struct)
              IMPORT_FROM              5 (Struct)
              STORE_NAME               5 (Struct)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('PAGE_SIZE',))
              IMPORT_NAME              6 (pydb_vm.io_layer.page)
              IMPORT_FROM              7 (PAGE_SIZE)
              STORE_NAME               7 (PAGE_SIZE)
              POP_TOP

  6           LOAD_SMALL_INT           1
              LOAD_CONST               4 (('BRANCH', 'ITEM', 'LEAF', 'MAX_FANOUT', 'Node'))
              IMPORT_NAME              8 (node)
              IMPORT_FROM              9 (BRANCH)
              STORE_NAME               9 (BRANCH)
              IMPORT_FROM             10 (ITEM)
              STORE_NAME              10 (ITEM)
              IMPORT_FROM             11 (LEAF)
              STORE_NAME              11 (LEAF)
              IMPORT_FROM             12 (MAX_FANOUT)
              STORE_NAME              12 (MAX_FANOUT)
              IMPORT_FROM             13 (Node)
              STORE_NAME              13 (Node)
              POP_TOP

  8           LOAD_NAME                5 (Struct)
              PUSH_NULL
              LOAD_CONST               5 ('<IQ4sHII')
              CALL                     1
              STORE_NAME              14 (META)

 11           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               6 (<code object BPlusTree at 0x7db29d602130, file "pydb_vm/index/btree.py", line 11>)
              MAKE_FUNCTION
              LOAD_CONST               7 ('BPlusTree')
              CALL                     2
              STORE_NAME              15 (BPlusTree)
              LOAD_CONST               8 (None)
              RETURN_VALUE

Disassembly of <code object BPlusTree at 0x7db29d602130, file "pydb_vm/index/btree.py", line 11>:
  --           MAKE_CELL                0 (__classdict__)

  11           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('BPlusTree')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          11
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  12           LOAD_CONST               1 (<code object __init__ at 0x7db29d7a1e30, file "pydb_vm/index/btree.py", line 12>)
               MAKE_FUNCTION
               STORE_NAME               4 (__init__)

  18           LOAD_NAME                5 (classmethod)

  19           LOAD_NAME                6 (MAX_FANOUT)
               BUILD_TUPLE              1
               LOAD_CONST               2 (<code object create at 0x4c14a60, file "pydb_vm/index/btree.py", line 18>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   1 (defaults)

  18           CALL                     0

  19           STORE_NAME               7 (create)

  30           LOAD_CONST               3 (<code object _read at 0x7db29dfe77e0, file "pydb_vm/index/btree.py", line 30>)
               MAKE_FUNCTION
               STORE_NAME               8 (_read)

  36           LOAD_CONST               4 (<code object _save at 0x7db29d7cbdf0, file "pydb_vm/index/btree.py", line 36>)
               MAKE_FUNCTION
               STORE_NAME               9 (_save)

  39           LOAD_CONST               5 (<code object _locate at 0x4ca0d00, file "pydb_vm/index/btree.py", line 39>)
               MAKE_FUNCTION
               STORE_NAME              10 (_locate)

  53           LOAD_CONST               6 (<code object scan at 0x4c69a00, file "pydb_vm/index/btree.py", line 53>)
               MAKE_FUNCTION
               STORE_NAME              11 (scan)

  72           LOAD_CONST               7 (<code object lookup at 0x7db29d736bc0, file "pydb_vm/index/btree.py", line 72>)
               MAKE_FUNCTION
               STORE_NAME              12 (lookup)

  75           LOAD_CONST               8 (<code object _allocate at 0x4ca3390, file "pydb_vm/index/btree.py", line 75>)
               MAKE_FUNCTION
               STORE_NAME              13 (_allocate)

  86           LOAD_CONST               9 (<code object _release at 0x7db29dfe7b40, file "pydb_vm/index/btree.py", line 86>)
               MAKE_FUNCTION
               STORE_NAME              14 (_release)

  93           LOAD_CONST              10 (<code object _split at 0x4ca4fb0, file "pydb_vm/index/btree.py", line 93>)
               MAKE_FUNCTION
               STORE_NAME              15 (_split)

 112           LOAD_CONST              11 (<code object _write_meta at 0x7db29dffe1f0, file "pydb_vm/index/btree.py", line 112>)
               MAKE_FUNCTION
               STORE_NAME              16 (_write_meta)

 117           LOAD_CONST              12 (<code object insert at 0x4cecef0, file "pydb_vm/index/btree.py", line 117>)
               MAKE_FUNCTION
               STORE_NAME              17 (insert)

 144           LOAD_CONST              13 (<code object _rebalance at 0x4c71590, file "pydb_vm/index/btree.py", line 144>)
               MAKE_FUNCTION
               STORE_NAME              18 (_rebalance)

 173           LOAD_CONST              14 (<code object delete at 0x4c4b0a0, file "pydb_vm/index/btree.py", line 173>)
               MAKE_FUNCTION
               STORE_NAME              19 (delete)
               LOAD_CONST              15 (('capacity', 'free', 'lsn', 'metadata', 'pages', 'root'))
               STORE_NAME              20 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              21 (__classdictcell__)
               LOAD_CONST              16 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x7db29d7a1e30, file "pydb_vm/index/btree.py", line 12>:
 12           RESUME                   0

 13           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (pages, metadata)
              SWAP                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               0 (pages)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (metadata)

 14           LOAD_GLOBAL              4 (META)
              LOAD_ATTR                7 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         1 (pages)
              LOAD_ATTR                9 (read + NULL|self)
              LOAD_FAST_BORROW         2 (metadata)
              CALL                     1
              CALL                     1
              UNPACK_SEQUENCE          6
              STORE_FAST_LOAD_FAST    48 (owner, self)
              STORE_ATTR               5 (lsn)
              STORE_FAST_LOAD_FAST    64 (magic, self)
              STORE_ATTR               6 (capacity)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               7 (root)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               8 (free)

 15           LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (owner, metadata)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        58 (to L3)
              NOT_TAKEN
              LOAD_FAST_BORROW         4 (magic)
              LOAD_CONST               0 (b'BPT1')
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        51 (to L3)
              NOT_TAKEN
              LOAD_SMALL_INT           3
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               12 (capacity)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN
              LOAD_GLOBAL             18 (MAX_FANOUT)
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       22 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             2 (to L2)
      L1:     POP_TOP
              JUMP_FORWARD            18 (to L3)
      L2:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (root)
              TO_BOOL
              POP_JUMP_IF_TRUE        12 (to L4)
              NOT_TAKEN

 16   L3:     LOAD_GLOBAL             21 (ValueError + NULL)
              LOAD_CONST               1 ('invalid B+ tree metadata')
              CALL                     1
              RAISE_VARARGS            1

 15   L4:     LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object create at 0x4c14a60, file "pydb_vm/index/btree.py", line 18>:
 18           RESUME                   0

 20           LOAD_SMALL_INT           3
              LOAD_FAST                2 (capacity)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN
              LOAD_GLOBAL              0 (MAX_FANOUT)
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_TRUE        14 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L2)
      L1:     POP_TOP

 21   L2:     LOAD_GLOBAL              3 (ValueError + NULL)
              LOAD_CONST               1 ('invalid B+ tree fanout')
              CALL                     1
              RAISE_VARARGS            1

 22   L3:     LOAD_FAST_BORROW         1 (pages)
              LOAD_ATTR                5 (allocate + NULL|self)
              CALL                     0
              STORE_FAST               3 (metadata)

 23           LOAD_FAST_BORROW         1 (pages)
              LOAD_ATTR                5 (allocate + NULL|self)
              CALL                     0
              STORE_FAST               4 (root)

 24           LOAD_FAST_BORROW         1 (pages)
              LOAD_ATTR                7 (write + NULL|self)
              LOAD_FAST_BORROW         4 (root)
              LOAD_GLOBAL              9 (Node + NULL)
              LOAD_GLOBAL             10 (LEAF)
              BUILD_LIST               0
              CALL                     2
              LOAD_ATTR               13 (encode + NULL|self)
              LOAD_FAST_BORROW         4 (root)
              CALL                     1
              CALL                     2
              POP_TOP

 25           LOAD_GLOBAL             15 (bytearray + NULL)
              LOAD_GLOBAL             16 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               5 (page)

 26           LOAD_GLOBAL             18 (META)
              LOAD_ATTR               21 (pack_into + NULL|self)
              LOAD_FAST_BORROW         5 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         3 (metadata)
              LOAD_SMALL_INT           0
              LOAD_CONST               2 (b'BPT1')
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (capacity, root)
              LOAD_SMALL_INT           0
              CALL                     8
              POP_TOP

 27           LOAD_FAST_BORROW         1 (pages)
              LOAD_ATTR                7 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 53 (metadata, page)
              CALL                     2
              POP_TOP

 28           LOAD_FAST_BORROW         0 (cls)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 19 (pages, metadata)
              CALL                     2
              RETURN_VALUE

Disassembly of <code object _read at 0x7db29dfe77e0, file "pydb_vm/index/btree.py", line 30>:
 30           RESUME                   0

 31           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (pages)
              LOAD_ATTR                3 (read + NULL|self)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              STORE_FAST               2 (frame)

 32           LOAD_GLOBAL              4 (int)
              LOAD_ATTR                7 (from_bytes + NULL|self)
              LOAD_FAST_BORROW         2 (frame)
              LOAD_CONST               0 (slice(None, 4, None))
              BINARY_OP               26 ([])
              LOAD_CONST               1 ('little')
              CALL                     2
              LOAD_FAST_BORROW         1 (page_id)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 33           LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               2 ('index page ID differs from its position')
              CALL                     1
              RAISE_VARARGS            1

 34   L1:     LOAD_GLOBAL             10 (Node)
              LOAD_ATTR               12 (decode)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 32 (frame, self)
              LOAD_ATTR               14 (capacity)
              CALL                     2
              RETURN_VALUE

Disassembly of <code object _save at 0x7db29d7cbdf0, file "pydb_vm/index/btree.py", line 36>:
 36           RESUME                   0

 37           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (pages)
              LOAD_ATTR                3 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page_id, node)
              LOAD_ATTR                5 (encode + NULL|self)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              CALL                     2
              POP_TOP
              LOAD_CONST               0 (None)
              RETURN_VALUE

Disassembly of <code object _locate at 0x4ca0d00, file "pydb_vm/index/btree.py", line 39>:
 39           RESUME                   0

 40           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (root)
              STORE_FAST               2 (page_id)

 41           BUILD_LIST               0
              STORE_FAST               3 (path)

 42           LOAD_GLOBAL              3 (set + NULL)
              CALL                     0
              STORE_FAST               4 (seen)

 43   L1:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (page_id, seen)
              CONTAINS_OP              1 (not in)
              POP_JUMP_IF_FALSE      149 (to L3)
              NOT_TAKEN

 44           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (_read + NULL|self)
              LOAD_FAST_BORROW         2 (page_id)
              CALL                     1
              STORE_FAST               5 (node)

 45           LOAD_FAST_BORROW         5 (node)
              LOAD_ATTR                6 (kind)
              LOAD_GLOBAL              8 (LEAF)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        5 (to L2)
              NOT_TAKEN

 46           LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (path, page_id)
              LOAD_FAST_BORROW         5 (node)
              BUILD_TUPLE              3
              RETURN_VALUE

 47   L2:     LOAD_FAST_BORROW         4 (seen)
              LOAD_ATTR               11 (add + NULL|self)
              LOAD_FAST_BORROW         2 (page_id)
              CALL                     1
              POP_TOP

 48           LOAD_GLOBAL             13 (max + NULL)
              LOAD_SMALL_INT           0
              LOAD_GLOBAL             15 (bisect_right + NULL)
              LOAD_FAST_BORROW         5 (node)
              LOAD_ATTR               16 (items)
              LOAD_FAST_BORROW         1 (pair)
              LOAD_CONST               1 (<code object <lambda> at 0x7db29d76ff00, file "pydb_vm/index/btree.py", line 48>)
              MAKE_FUNCTION
              LOAD_CONST               2 (('key',))
              CALL_KW                  3
              LOAD_SMALL_INT           1
              BINARY_OP               10 (-)
              CALL                     2
              STORE_FAST               6 (pos)

 49           LOAD_FAST_BORROW         3 (path)
              LOAD_ATTR               19 (append + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 37 (page_id, node)
              LOAD_FAST_BORROW         6 (pos)
              BUILD_TUPLE              3
              CALL                     1
              POP_TOP

 50           LOAD_FAST_BORROW         5 (node)
              LOAD_ATTR               16 (items)
              LOAD_FAST_BORROW         6 (pos)
              BINARY_OP               26 ([])
              LOAD_SMALL_INT           2
              BINARY_OP               26 ([])
              STORE_FAST               2 (page_id)
              JUMP_BACKWARD          154 (to L1)

 51   L3:     LOAD_GLOBAL             21 (ValueError + NULL)
              LOAD_CONST               3 ('cycle in B+ tree branches')
              CALL                     1
              RAISE_VARARGS            1

Disassembly of <code object <lambda> at 0x7db29d76ff00, file "pydb_vm/index/btree.py", line 48>:
 48           RESUME                   0
              LOAD_FAST_BORROW         0 (entry)
              LOAD_CONST               0 (slice(None, 2, None))
              BINARY_OP               26 ([])
              RETURN_VALUE

Disassembly of <code object scan at 0x4c69a00, file "pydb_vm/index/btree.py", line 53>:
  53            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  55            LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (low, high)
                COMPARE_OP             148 (bool(>))
                POP_JUMP_IF_FALSE        3 (to L2)
                NOT_TAKEN

  56            LOAD_CONST               1 (None)
                RETURN_VALUE

  57    L2:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (_locate + NULL|self)
                LOAD_FAST_BORROW         1 (low)
                LOAD_SMALL_INT           0
                BUILD_TUPLE              2
                CALL                     1
                UNPACK_SEQUENCE          3
                STORE_FAST_STORE_FAST   52 (_, page_id)
                STORE_FAST               5 (node)

  58            LOAD_GLOBAL              3 (bisect_left + NULL)
                LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR                4 (items)
                LOAD_FAST_BORROW         1 (low)
                LOAD_SMALL_INT           0
                BUILD_TUPLE              2
                CALL                     2
                STORE_FAST               6 (pos)

  59    L3:     NOP

  60            LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR                4 (items)
                LOAD_FAST_BORROW         6 (pos)
                LOAD_CONST               1 (None)
                BINARY_SLICE
                GET_ITER
        L4:     FOR_ITER                24 (to L6)
                STORE_FAST               7 (entry)

  61            LOAD_FAST_BORROW         7 (entry)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         2 (high)
                COMPARE_OP             148 (bool(>))
                POP_JUMP_IF_FALSE        4 (to L5)
                NOT_TAKEN

  62            POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  63    L5:     LOAD_FAST_BORROW         7 (entry)
                YIELD_VALUE              0
                RESUME                   5
                POP_TOP
                JUMP_BACKWARD           26 (to L4)

  60    L6:     END_FOR
                POP_ITER

  64            LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR                6 (next)
                TO_BOOL
                POP_JUMP_IF_TRUE         3 (to L9)
        L7:     NOT_TAKEN

  65    L8:     LOAD_CONST               1 (None)
                RETURN_VALUE

  66    L9:     LOAD_FAST_LOAD_FAST     69 (page_id, node)
                LOAD_ATTR                6 (next)
                LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR                4 (items)
                LOAD_CONST               3 (-1)
                BINARY_OP               26 ([])
                STORE_FAST_STORE_FAST  148 (last, page_id)
                STORE_FAST               8 (previous)

  67            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (_read + NULL|self)
                LOAD_FAST_BORROW         4 (page_id)
                CALL                     1
                STORE_FAST               5 (node)

  68            LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR               10 (kind)
                LOAD_GLOBAL             12 (LEAF)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_TRUE        60 (to L12)
                NOT_TAKEN
                LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR               14 (prev)
                LOAD_FAST_BORROW         8 (previous)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_TRUE        43 (to L12)
                NOT_TAKEN
                LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR                4 (items)
                TO_BOOL
                POP_JUMP_IF_FALSE       25 (to L12)
       L10:     NOT_TAKEN
       L11:     LOAD_FAST_BORROW         5 (node)
                LOAD_ATTR                4 (items)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         9 (last)
                COMPARE_OP              58 (bool(<=))
                POP_JUMP_IF_FALSE       12 (to L13)
                NOT_TAKEN

  69   L12:     LOAD_GLOBAL             17 (ValueError + NULL)
                LOAD_CONST               2 ('invalid link between index leaves')
                CALL                     1
                RAISE_VARARGS            1

  70   L13:     LOAD_SMALL_INT           0
                STORE_FAST               6 (pos)
                JUMP_BACKWARD          207 (to L3)

  --   L14:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L7 -> L14 [0] lasti
  L8 to L10 -> L14 [0] lasti
  L11 to L14 -> L14 [0] lasti

Disassembly of <code object lookup at 0x7db29d736bc0, file "pydb_vm/index/btree.py", line 72>:
 72           RESUME                   0

 73           LOAD_CONST               0 (<code object <genexpr> at 0x7db29d7ea230, file "pydb_vm/index/btree.py", line 73>)
              MAKE_FUNCTION
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                1 (scan + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 17 (key, key)
              CALL                     2
              GET_ITER
              CALL                     0
              RETURN_VALUE

Disassembly of <code object <genexpr> at 0x7db29d7ea230, file "pydb_vm/index/btree.py", line 73>:
  73           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                 9 (to L3)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   18 (_, record_id)
               LOAD_FAST_BORROW         2 (record_id)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           11 (to L2)
       L3:     END_FOR
               POP_ITER
               LOAD_CONST               0 (None)
               RETURN_VALUE

  --   L4:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L4 -> L4 [0] lasti

Disassembly of <code object _allocate at 0x4ca3390, file "pydb_vm/index/btree.py", line 75>:
 75           RESUME                   0

 76           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (free)
              TO_BOOL
              POP_JUMP_IF_TRUE        27 (to L1)
              NOT_TAKEN

 77           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (pages)
              LOAD_ATTR                5 (allocate + NULL|self)
              CALL                     0
              RETURN_VALUE

 78   L1:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (free)
              STORE_FAST               1 (page_id)

 79           LOAD_GLOBAL              6 (META)
              LOAD_ATTR                9 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (pages)
              LOAD_ATTR               11 (read + NULL|self)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              CALL                     1
              UNPACK_SEQUENCE          6
              STORE_FAST_STORE_FAST   35 (owner, _)
              STORE_FAST_STORE_FAST   67 (tag, _)
              STORE_FAST_STORE_FAST   83 (nxt, _)

 80           LOAD_FAST_BORROW         4 (tag)
              LOAD_CONST               0 (b'BPF1')
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        13 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 33 (owner, page_id)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE         7 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 81 (nxt, page_id)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

 81   L2:     LOAD_GLOBAL             13 (ValueError + NULL)
              LOAD_CONST               1 ('invalid B+ tree free list')
              CALL                     1
              RAISE_VARARGS            1

 82   L3:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 80 (nxt, self)
              STORE_ATTR               0 (free)

 83           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               15 (_write_meta + NULL|self)
              CALL                     0
              POP_TOP

 84           LOAD_FAST_BORROW         1 (page_id)
              RETURN_VALUE

Disassembly of <code object _release at 0x7db29dfe7b40, file "pydb_vm/index/btree.py", line 86>:
 86           RESUME                   0

 87           LOAD_GLOBAL              1 (bytearray + NULL)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               2 (page)

 88           LOAD_GLOBAL              4 (META)
              LOAD_ATTR                7 (pack_into + NULL|self)
              LOAD_FAST_BORROW         2 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         1 (page_id)
              LOAD_SMALL_INT           0
              LOAD_CONST               1 (b'BPF1')
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (free)
              LOAD_SMALL_INT           0
              CALL                     8
              POP_TOP

 89           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               10 (pages)
              LOAD_ATTR               13 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page_id, page)
              CALL                     2
              POP_TOP

 90           LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (page_id, self)
              STORE_ATTR               4 (free)

 91           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               15 (_write_meta + NULL|self)
              CALL                     0
              POP_TOP
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object _split at 0x4ca4fb0, file "pydb_vm/index/btree.py", line 93>:
 93           RESUME                   0

 95           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         2 (node)
              LOAD_ATTR                2 (items)
              CALL                     1
              LOAD_SMALL_INT           2
              BINARY_OP                2 (//)
              STORE_FAST               3 (middle)

 96           LOAD_GLOBAL              5 (Node + NULL)
              LOAD_FAST_BORROW         2 (node)
              LOAD_ATTR                6 (kind)
              LOAD_FAST_BORROW         2 (node)
              LOAD_ATTR                2 (items)
              LOAD_FAST_BORROW         3 (middle)
              LOAD_CONST               1 (None)
              BINARY_SLICE
              CALL                     2
              STORE_FAST               4 (right)

 97           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                9 (_allocate + NULL|self)
              CALL                     0
              STORE_FAST               5 (right_id)

 98           LOAD_FAST_BORROW         2 (node)
              LOAD_ATTR                6 (kind)
              LOAD_GLOBAL             10 (LEAF)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE      159 (to L4)
              NOT_TAKEN

 99           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page_id, node)
              LOAD_ATTR               12 (next)
              SWAP                     2
              LOAD_FAST_BORROW         4 (right)
              STORE_ATTR               7 (prev)
              LOAD_FAST_BORROW         4 (right)
              STORE_ATTR               6 (next)

100           LOAD_FAST_BORROW         4 (right)
              LOAD_ATTR               12 (next)
              TO_BOOL
              POP_JUMP_IF_FALSE      111 (to L3)
              NOT_TAKEN

101           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               17 (_read + NULL|self)
              LOAD_FAST_BORROW         4 (right)
              LOAD_ATTR               12 (next)
              CALL                     1
              STORE_FAST               6 (successor)

102           LOAD_FAST_BORROW         6 (successor)
              LOAD_ATTR                6 (kind)
              LOAD_GLOBAL             10 (LEAF)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        18 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (successor)
              LOAD_ATTR               14 (prev)
              LOAD_FAST_BORROW         1 (page_id)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L2)
              NOT_TAKEN

103   L1:     LOAD_GLOBAL             19 (ValueError + NULL)
              LOAD_CONST               2 ('inconsistent successor back link')
              CALL                     1
              RAISE_VARARGS            1

104   L2:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (right_id, successor)
              STORE_ATTR               7 (prev)

105           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               21 (_save + NULL|self)
              LOAD_FAST_BORROW         4 (right)
              LOAD_ATTR               12 (next)
              LOAD_FAST_BORROW         6 (successor)
              CALL                     2
              POP_TOP

106   L3:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 82 (right_id, node)
              STORE_ATTR               6 (next)

107   L4:     LOAD_FAST_BORROW         2 (node)
              LOAD_ATTR                2 (items)
              LOAD_FAST_BORROW         3 (middle)
              LOAD_CONST               1 (None)
              BUILD_SLICE              2
              DELETE_SUBSCR

108           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               21 (_save + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page_id, node)
              CALL                     2
              POP_TOP

109           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               21 (_save + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (right_id, right)
              CALL                     2
              POP_TOP

110           BUILD_LIST               0
              LOAD_FAST_BORROW         4 (right)
              LOAD_ATTR                2 (items)
              LOAD_SMALL_INT           0
              BINARY_OP               26 ([])
              LOAD_CONST               3 (slice(None, 2, None))
              BINARY_OP               26 ([])
              LIST_EXTEND              1
              LOAD_FAST_BORROW         5 (right_id)
              LIST_APPEND              1
              CALL_INTRINSIC_1         6 (INTRINSIC_LIST_TO_TUPLE)
              RETURN_VALUE

Disassembly of <code object _write_meta at 0x7db29dffe1f0, file "pydb_vm/index/btree.py", line 112>:
112           RESUME                   0

113           LOAD_GLOBAL              1 (bytearray + NULL)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               1 (page)

114           LOAD_GLOBAL              4 (META)
              LOAD_ATTR                7 (pack_into + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (metadata)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               10 (lsn)
              LOAD_CONST               1 (b'BPT1')
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               12 (capacity)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (root)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               16 (free)
              CALL                     8
              POP_TOP

115           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               18 (pages)
              LOAD_ATTR               21 (write + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (metadata)
              LOAD_FAST_BORROW         1 (page)
              CALL                     2
              POP_TOP
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object insert at 0x4cecef0, file "pydb_vm/index/btree.py", line 117>:
117           RESUME                   0

119           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (key, record_id)
              BUILD_TUPLE              2
              STORE_FAST               3 (pair)

120           LOAD_GLOBAL              0 (ITEM)
              LOAD_GLOBAL              2 (LEAF)
              BINARY_OP               26 ([])
              LOAD_ATTR                4 (pack)
              PUSH_NULL
              LOAD_FAST_BORROW         3 (pair)
              PUSH_NULL
              CALL_FUNCTION_EX
              POP_TOP

121           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                7 (_locate + NULL|self)
              LOAD_FAST_BORROW         3 (pair)
              CALL                     1
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   69 (path, page_id)
              STORE_FAST               6 (node)

122           LOAD_GLOBAL              9 (bisect_left + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               10 (items)
              LOAD_FAST_BORROW         3 (pair)
              CALL                     2
              STORE_FAST               7 (pos)

123           LOAD_FAST_BORROW         7 (pos)
              LOAD_GLOBAL             13 (len + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               10 (items)
              CALL                     1
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       27 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               10 (items)
              LOAD_FAST_BORROW         7 (pos)
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         3 (pair)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN

124           LOAD_CONST               1 (False)
              RETURN_VALUE

125   L1:     LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               10 (items)
              LOAD_ATTR               15 (insert + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 115 (pos, pair)
              CALL                     2
              POP_TOP

126   L2:     NOP

127           BUILD_LIST               0
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               10 (items)
              LOAD_SMALL_INT           0
              BINARY_OP               26 ([])
              LOAD_CONST               3 (slice(None, 2, None))
              BINARY_OP               26 ([])
              LIST_EXTEND              1
              LOAD_FAST_BORROW         5 (page_id)
              LIST_APPEND              1
              CALL_INTRINSIC_1         6 (INTRINSIC_LIST_TO_TUPLE)
              STORE_FAST               8 (left)

128           LOAD_GLOBAL             13 (len + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               10 (items)
              CALL                     1
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               16 (capacity)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       20 (to L3)
              NOT_TAKEN

129           LOAD_FAST_BORROW_LOAD_FAST_BORROW 128 (left, self)
              LOAD_ATTR               19 (_split + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (page_id, node)
              CALL                     2
              BUILD_LIST               2
              STORE_FAST               9 (replacement)
              JUMP_FORWARD            20 (to L4)

131   L3:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               21 (_save + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (page_id, node)
              CALL                     2
              POP_TOP

132           LOAD_FAST_BORROW         8 (left)
              BUILD_LIST               1
              STORE_FAST               9 (replacement)

133   L4:     LOAD_FAST_BORROW         4 (path)
              TO_BOOL
              POP_JUMP_IF_TRUE        98 (to L6)
              NOT_TAKEN

134           LOAD_GLOBAL             13 (len + NULL)
              LOAD_FAST_BORROW         9 (replacement)
              CALL                     1
              LOAD_SMALL_INT           2
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       80 (to L5)
              NOT_TAKEN

135           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               23 (_allocate + NULL|self)
              CALL                     0
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              12 (root)

136           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               21 (_save + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               24 (root)
              LOAD_GLOBAL             27 (Node + NULL)
              LOAD_GLOBAL             28 (BRANCH)
              LOAD_FAST_BORROW         9 (replacement)
              CALL                     2
              CALL                     2
              POP_TOP

137           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               31 (_write_meta + NULL|self)
              CALL                     0
              POP_TOP

138   L5:     LOAD_CONST               2 (True)
              RETURN_VALUE

139   L6:     LOAD_FAST_BORROW         4 (path)
              LOAD_ATTR               33 (pop + NULL|self)
              CALL                     0
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   86 (page_id, node)
              STORE_FAST               7 (pos)

140           LOAD_FAST_BORROW_LOAD_FAST_BORROW 150 (replacement, node)
              LOAD_ATTR               10 (items)
              LOAD_FAST_BORROW         7 (pos)
              BINARY_OP               26 ([])
              BUILD_LIST               1
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        3 (to L7)
              NOT_TAKEN

141           LOAD_CONST               2 (True)
              RETURN_VALUE

142   L7:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 150 (replacement, node)
              LOAD_ATTR               10 (items)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 119 (pos, pos)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)
              STORE_SLICE
              EXTENDED_ARG             1
              JUMP_BACKWARD          280 (to L2)

Disassembly of <code object _rebalance at 0x4c71590, file "pydb_vm/index/btree.py", line 144>:
144            RESUME                   0

146            LOAD_GLOBAL              1 (max + NULL)
               LOAD_FAST_BORROW         2 (pos)
               LOAD_SMALL_INT           1
               BINARY_OP               10 (-)
               LOAD_SMALL_INT           0
               CALL                     2
               STORE_FAST               4 (first)

147            LOAD_CONST               1 (<code object <genexpr> at 0x7db29d7b7cc0, file "pydb_vm/index/btree.py", line 147>)
               MAKE_FUNCTION
               LOAD_FAST_BORROW         1 (parent)
               LOAD_ATTR                2 (items)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 68 (first, first)
               LOAD_SMALL_INT           2
               BINARY_OP                0 (+)
               BINARY_SLICE
               GET_ITER
               CALL                     0
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   86 (left_id, right_id)

148            LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (pos, first)
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE        3 (to L1)
               NOT_TAKEN
               LOAD_FAST                3 (child)
               JUMP_FORWARD            16 (to L2)
       L1:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                5 (_read + NULL|self)
               LOAD_FAST_BORROW         5 (left_id)
               CALL                     1
       L2:     STORE_FAST               7 (left)

149            LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (pos, first)
               LOAD_SMALL_INT           1
               BINARY_OP                0 (+)
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE        3 (to L3)
               NOT_TAKEN
               LOAD_FAST                3 (child)
               JUMP_FORWARD            16 (to L4)
       L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                5 (_read + NULL|self)
               LOAD_FAST_BORROW         6 (right_id)
               CALL                     1
       L4:     STORE_FAST               8 (right)

150            LOAD_FAST_BORROW         7 (left)
               LOAD_ATTR                6 (kind)
               LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR                6 (kind)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_FALSE       12 (to L5)
               NOT_TAKEN

151            LOAD_GLOBAL              9 (ValueError + NULL)
               LOAD_CONST               2 ('B+ tree siblings have different kinds')
               CALL                     1
               RAISE_VARARGS            1

152    L5:     LOAD_FAST_BORROW         7 (left)
               LOAD_ATTR                2 (items)
               LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR                2 (items)
               BINARY_OP                0 (+)
               STORE_FAST               9 (items)

153            LOAD_GLOBAL             11 (len + NULL)
               LOAD_FAST_BORROW         9 (items)
               CALL                     1
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               12 (capacity)
               COMPARE_OP             148 (bool(>))
               POP_JUMP_IF_FALSE      108 (to L6)
               NOT_TAKEN

154            LOAD_GLOBAL             11 (len + NULL)
               LOAD_FAST_BORROW         9 (items)
               CALL                     1
               LOAD_SMALL_INT           2
               BINARY_OP                2 (//)
               STORE_FAST              10 (middle)

155            LOAD_FAST_BORROW         9 (items)
               LOAD_CONST               3 (None)
               LOAD_FAST_BORROW        10 (middle)
               BINARY_SLICE
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 154 (items, middle)
               LOAD_CONST               3 (None)
               BINARY_SLICE
               SWAP                     2
               LOAD_FAST_BORROW         7 (left)
               STORE_ATTR               1 (items)
               LOAD_FAST_BORROW         8 (right)
               STORE_ATTR               1 (items)

156            LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               15 (_save + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 104 (right_id, right)
               CALL                     2
               POP_TOP

157            BUILD_LIST               0
               LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR                2 (items)
               LOAD_SMALL_INT           0
               BINARY_OP               26 ([])
               LOAD_CONST               4 (slice(None, 2, None))
               BINARY_OP               26 ([])
               LIST_EXTEND              1
               LOAD_FAST_BORROW         6 (right_id)
               LIST_APPEND              1
               CALL_INTRINSIC_1         6 (INTRINSIC_LIST_TO_TUPLE)
               LOAD_FAST_BORROW         1 (parent)
               LOAD_ATTR                2 (items)
               LOAD_FAST_BORROW         4 (first)
               LOAD_SMALL_INT           1
               BINARY_OP                0 (+)
               STORE_SUBSCR
               JUMP_FORWARD           209 (to L10)

159    L6:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 151 (items, left)
               STORE_ATTR               1 (items)

160            LOAD_FAST_BORROW         7 (left)
               LOAD_ATTR                6 (kind)
               LOAD_GLOBAL             16 (LEAF)
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE      146 (to L9)
               NOT_TAKEN

161            LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR               18 (next)
               LOAD_FAST_BORROW         7 (left)
               STORE_ATTR               9 (next)

162            LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR               18 (next)
               TO_BOOL
               POP_JUMP_IF_FALSE      111 (to L9)
               NOT_TAKEN

163            LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                5 (_read + NULL|self)
               LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR               18 (next)
               CALL                     1
               STORE_FAST              11 (successor)

164            LOAD_FAST_BORROW        11 (successor)
               LOAD_ATTR                6 (kind)
               LOAD_GLOBAL             16 (LEAF)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_TRUE        18 (to L7)
               NOT_TAKEN
               LOAD_FAST_BORROW        11 (successor)
               LOAD_ATTR               20 (prev)
               LOAD_FAST_BORROW         6 (right_id)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_FALSE       12 (to L8)
               NOT_TAKEN

165    L7:     LOAD_GLOBAL              9 (ValueError + NULL)
               LOAD_CONST               5 ('inconsistent successor back link')
               CALL                     1
               RAISE_VARARGS            1

166    L8:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 91 (left_id, successor)
               STORE_ATTR              10 (prev)

167            LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               15 (_save + NULL|self)
               LOAD_FAST_BORROW         8 (right)
               LOAD_ATTR               18 (next)
               LOAD_FAST_BORROW        11 (successor)
               CALL                     2
               POP_TOP

168    L9:     LOAD_FAST_BORROW         1 (parent)
               LOAD_ATTR                2 (items)
               LOAD_FAST_BORROW         4 (first)
               LOAD_SMALL_INT           1
               BINARY_OP                0 (+)
               DELETE_SUBSCR

169            LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               23 (_release + NULL|self)
               LOAD_FAST_BORROW         6 (right_id)
               CALL                     1
               POP_TOP

170   L10:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               15 (_save + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 87 (left_id, left)
               CALL                     2
               POP_TOP

171            BUILD_LIST               0
               LOAD_FAST_BORROW         7 (left)
               LOAD_ATTR                2 (items)
               LOAD_SMALL_INT           0
               BINARY_OP               26 ([])
               LOAD_CONST               4 (slice(None, 2, None))
               BINARY_OP               26 ([])
               LIST_EXTEND              1
               LOAD_FAST_BORROW         5 (left_id)
               LIST_APPEND              1
               CALL_INTRINSIC_1         6 (INTRINSIC_LIST_TO_TUPLE)
               LOAD_FAST_BORROW         1 (parent)
               LOAD_ATTR                2 (items)
               LOAD_FAST_BORROW         4 (first)
               STORE_SUBSCR
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object <genexpr> at 0x7db29d7b7cc0, file "pydb_vm/index/btree.py", line 147>:
 147           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                13 (to L3)
               STORE_FAST_LOAD_FAST    17 (entry, entry)
               LOAD_SMALL_INT           2
               BINARY_OP               26 ([])
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           15 (to L2)
       L3:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L4:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L4 -> L4 [0] lasti

Disassembly of <code object delete at 0x4c4b0a0, file "pydb_vm/index/btree.py", line 173>:
173           RESUME                   0

175           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (key, record_id)
              BUILD_TUPLE              2
              STORE_FAST               3 (pair)

176           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                1 (_locate + NULL|self)
              LOAD_FAST_BORROW         3 (pair)
              CALL                     1
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   69 (path, page_id)
              STORE_FAST               6 (node)

177           LOAD_GLOBAL              3 (bisect_left + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              LOAD_FAST_BORROW         3 (pair)
              CALL                     2
              STORE_FAST               7 (pos)

178           LOAD_FAST_BORROW         7 (pos)
              LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              CALL                     1
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_TRUE        25 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              LOAD_FAST_BORROW         7 (pos)
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         3 (pair)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE        3 (to L2)
              NOT_TAKEN

179   L1:     LOAD_CONST               1 (False)
              RETURN_VALUE

180   L2:     LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              LOAD_FAST_BORROW         7 (pos)
              DELETE_SUBSCR

181   L3:     LOAD_FAST_BORROW         4 (path)
              TO_BOOL
              POP_JUMP_IF_FALSE      180 (to L7)
              NOT_TAKEN

182           LOAD_FAST_BORROW         4 (path)
              LOAD_ATTR                9 (pop + NULL|self)
              CALL                     0
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST  137 (parent_id, parent)
              STORE_FAST               7 (pos)

183           LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              CALL                     1
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               10 (capacity)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)
              LOAD_SMALL_INT           2
              BINARY_OP                2 (//)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       20 (to L4)
              NOT_TAKEN

184           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               13 (_rebalance + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 151 (parent, pos)
              LOAD_FAST_BORROW         6 (node)
              CALL                     3
              POP_TOP
              JUMP_FORWARD            87 (to L6)

186   L4:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               15 (_save + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (page_id, node)
              CALL                     2
              POP_TOP

187           BUILD_LIST               0
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              LOAD_SMALL_INT           0
              BINARY_OP               26 ([])
              LOAD_CONST               2 (slice(None, 2, None))
              BINARY_OP               26 ([])
              LIST_EXTEND              1
              LOAD_FAST_BORROW         5 (page_id)
              LIST_APPEND              1
              CALL_INTRINSIC_1         6 (INTRINSIC_LIST_TO_TUPLE)
              STORE_FAST              10 (route)

188           LOAD_FAST_BORROW_LOAD_FAST_BORROW 169 (route, parent)
              LOAD_ATTR                4 (items)
              LOAD_FAST_BORROW         7 (pos)
              BINARY_OP               26 ([])
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        3 (to L5)
              NOT_TAKEN

189           LOAD_CONST               3 (True)
              RETURN_VALUE

190   L5:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 169 (route, parent)
              LOAD_ATTR                4 (items)
              LOAD_FAST_BORROW         7 (pos)
              STORE_SUBSCR

191   L6:     LOAD_FAST_LOAD_FAST    137 (parent_id, parent)
              STORE_FAST_STORE_FAST  101 (node, page_id)
              JUMP_BACKWARD          187 (to L3)

192   L7:     LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR               16 (kind)
              LOAD_GLOBAL             18 (BRANCH)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       77 (to L8)
              NOT_TAKEN
              LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              CALL                     1
              LOAD_SMALL_INT           1
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       51 (to L8)
              NOT_TAKEN

193           LOAD_FAST_BORROW         6 (node)
              LOAD_ATTR                4 (items)
              LOAD_SMALL_INT           0
              BINARY_OP               26 ([])
              LOAD_SMALL_INT           2
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              10 (root)

194           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               23 (_release + NULL|self)
              LOAD_FAST_BORROW         5 (page_id)
              CALL                     1
              POP_TOP

197           LOAD_CONST               3 (True)
              RETURN_VALUE

196   L8:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               15 (_save + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (page_id, node)
              CALL                     2
              POP_TOP

197           LOAD_CONST               3 (True)
              RETURN_VALUE

```

### pydb_vm/index/node.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Fixed-size B+ tree nodes ordered by (signed integer key, unsigned record ID).')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('dataclass',))
              IMPORT_NAME              1 (dataclasses)
              IMPORT_FROM              2 (dataclass)
              STORE_NAME               2 (dataclass)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('Struct',))
              IMPORT_NAME              3 (struct)
              IMPORT_FROM              4 (Struct)
              STORE_NAME               4 (Struct)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('PAGE_SIZE',))
              IMPORT_NAME              5 (pydb_vm.io_layer.page)
              IMPORT_FROM              6 (PAGE_SIZE)
              STORE_NAME               6 (PAGE_SIZE)
              POP_TOP

  7           LOAD_NAME                4 (Struct)
              PUSH_NULL
              LOAD_CONST               4 ('<IQ4sHII')
              CALL                     1
              STORE_NAME               7 (HEADER)

  8           LOAD_CONST               5 (b'BPL1')
              LOAD_CONST               6 (b'BPI1')
              SWAP                     2
              STORE_NAME               8 (LEAF)
              STORE_NAME               9 (BRANCH)

  9           LOAD_NAME                8 (LEAF)
              LOAD_NAME                4 (Struct)
              PUSH_NULL
              LOAD_CONST               7 ('<qQ')
              CALL                     1
              LOAD_NAME                9 (BRANCH)
              LOAD_NAME                4 (Struct)
              PUSH_NULL
              LOAD_CONST               8 ('<qQI')
              CALL                     1
              BUILD_MAP                2
              STORE_NAME              10 (ITEM)

 10           LOAD_NAME                6 (PAGE_SIZE)
              LOAD_NAME                7 (HEADER)
              LOAD_ATTR               22 (size)
              BINARY_OP               10 (-)
              LOAD_NAME               10 (ITEM)
              LOAD_NAME                9 (BRANCH)
              BINARY_OP               26 ([])
              LOAD_ATTR               22 (size)
              BINARY_OP                2 (//)
              STORE_NAME              12 (MAX_FANOUT)

 13           LOAD_NAME                2 (dataclass)

 14           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               9 (<code object Node at 0x7db29d645a50, file "pydb_vm/index/node.py", line 13>)
              MAKE_FUNCTION
              LOAD_CONST              10 ('Node')
              CALL                     2

 13           CALL                     0

 14           STORE_NAME              13 (Node)
              LOAD_CONST              11 (None)
              RETURN_VALUE

Disassembly of <code object Node at 0x7db29d645a50, file "pydb_vm/index/node.py", line 13>:
  --           MAKE_CELL                0 (__classdict__)

  13           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('Node')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          13
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  17           LOAD_SMALL_INT           0
               STORE_NAME               4 (prev)

  18           LOAD_SMALL_INT           0
               STORE_NAME               5 (next)

  19           LOAD_SMALL_INT           0
               STORE_NAME               6 (lsn)

  21           LOAD_CONST               6 ((0,))
               LOAD_CONST               1 (<code object encode at 0x4bab820, file "pydb_vm/index/node.py", line 21>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   1 (defaults)
               STORE_NAME               7 (encode)

  29           LOAD_NAME                8 (classmethod)

  30           LOAD_CONST               2 (<code object decode at 0x4b49a80, file "pydb_vm/index/node.py", line 29>)
               MAKE_FUNCTION

  29           CALL                     0

  30           STORE_NAME               9 (decode)

  13           LOAD_FAST_BORROW         0 (__classdict__)
               BUILD_TUPLE              1
               LOAD_CONST               3 (<code object __annotate__ at 0x7db29d7cb340, file "pydb_vm/index/node.py", line 13>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_NAME              10 (__annotate_func__)
               LOAD_CONST               4 (())
               STORE_NAME              11 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              12 (__classdictcell__)
               LOAD_CONST               5 (None)
               RETURN_VALUE

Disassembly of <code object encode at 0x4bab820, file "pydb_vm/index/node.py", line 21>:
 21           RESUME                   0

 22           LOAD_GLOBAL              1 (bytearray + NULL)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               2 (page)

 23           LOAD_GLOBAL              4 (HEADER)
              LOAD_ATTR                7 (pack_into + NULL|self)
              LOAD_FAST_BORROW         2 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (page_id, self)
              LOAD_ATTR                8 (lsn)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               10 (kind)
              LOAD_GLOBAL             13 (len + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (items)
              CALL                     1
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               16 (prev)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               18 (next)
              CALL                     8
              POP_TOP

 24           LOAD_GLOBAL             20 (ITEM)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               10 (kind)
              BINARY_OP               26 ([])
              STORE_FAST               3 (layout)

 25           LOAD_GLOBAL             23 (enumerate + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (items)
              CALL                     1
              GET_ITER
      L1:     FOR_ITER                63 (to L2)
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   69 (n, item)

 26           LOAD_FAST_BORROW         3 (layout)
              LOAD_ATTR                6 (pack_into)
              PUSH_NULL
              LOAD_FAST_BORROW         2 (page)
              LOAD_GLOBAL              4 (HEADER)
              LOAD_ATTR               24 (size)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 67 (n, layout)
              LOAD_ATTR               24 (size)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              BUILD_LIST               2
              LOAD_FAST_BORROW         5 (item)
              LIST_EXTEND              1
              CALL_INTRINSIC_1         6 (INTRINSIC_LIST_TO_TUPLE)
              PUSH_NULL
              CALL_FUNCTION_EX
              POP_TOP
              JUMP_BACKWARD           65 (to L1)

 25   L2:     END_FOR
              POP_ITER

 27           LOAD_FAST_BORROW         2 (page)
              RETURN_VALUE

Disassembly of <code object decode at 0x4b49a80, file "pydb_vm/index/node.py", line 29>:
 29           RESUME                   0

 31           LOAD_GLOBAL              0 (HEADER)
              LOAD_ATTR                3 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         1 (page)
              CALL                     1
              UNPACK_SEQUENCE          6
              STORE_FAST_STORE_FAST   52 (_, lsn)
              STORE_FAST_STORE_FAST   86 (kind, count)
              STORE_FAST_STORE_FAST  120 (prev, nxt)

 32           LOAD_FAST_BORROW         5 (kind)
              LOAD_GLOBAL              4 (ITEM)
              CONTAINS_OP              1 (not in)
              POP_JUMP_IF_TRUE        26 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 98 (count, capacity)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_TRUE        20 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         5 (kind)
              LOAD_GLOBAL              6 (BRANCH)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       20 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (count)
              TO_BOOL
              POP_JUMP_IF_TRUE        12 (to L2)
              NOT_TAKEN

 33   L1:     LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               0 ('invalid B+ tree node header')
              CALL                     1
              RAISE_VARARGS            1

 34   L2:     LOAD_GLOBAL              4 (ITEM)
              LOAD_FAST_BORROW         5 (kind)
              BINARY_OP               26 ([])
              STORE_FAST               9 (layout)

 35           LOAD_GLOBAL              0 (HEADER)
              LOAD_ATTR               10 (size)
              LOAD_FAST_BORROW         9 (layout)
              LOAD_ATTR               10 (size)
              LOAD_FAST_BORROW         6 (count)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST              10 (end)

 36           LOAD_GLOBAL             13 (list + NULL)
              LOAD_FAST_BORROW         9 (layout)
              LOAD_ATTR               15 (iter_unpack + NULL|self)
              LOAD_GLOBAL             17 (memoryview + NULL)
              LOAD_FAST_BORROW         1 (page)
              CALL                     1
              LOAD_GLOBAL              0 (HEADER)
              LOAD_ATTR               10 (size)
              LOAD_FAST_BORROW        10 (end)
              BINARY_SLICE
              CALL                     1
              CALL                     1
              STORE_FAST              11 (items)

 37           LOAD_GLOBAL             18 (any)
              COPY                     1
              LOAD_COMMON_CONSTANT     4 (<built-in function any>)
              IS_OP                    0 (is)
              POP_JUMP_IF_FALSE       44 (to L6)
              NOT_TAKEN
              POP_TOP
              LOAD_CONST               1 (<code object <genexpr> at 0x7db29d621a10, file "pydb_vm/index/node.py", line 37>)
              MAKE_FUNCTION
              LOAD_GLOBAL             21 (zip + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 187 (items, items)
              LOAD_CONST               2 (slice(1, None, None))
              BINARY_OP               26 ([])
              CALL                     2
              GET_ITER
              CALL                     0
      L3:     FOR_ITER                12 (to L5)
              TO_BOOL
              POP_JUMP_IF_TRUE         3 (to L4)
              NOT_TAKEN
              JUMP_BACKWARD           11 (to L3)
      L4:     POP_ITER
              LOAD_CONST               3 (True)
              JUMP_FORWARD            33 (to L7)
      L5:     END_FOR
              POP_ITER
              LOAD_CONST               4 (False)
              JUMP_FORWARD            29 (to L7)
      L6:     PUSH_NULL
              LOAD_CONST               1 (<code object <genexpr> at 0x7db29d621a10, file "pydb_vm/index/node.py", line 37>)
              MAKE_FUNCTION
              LOAD_GLOBAL             21 (zip + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 187 (items, items)
              LOAD_CONST               2 (slice(1, None, None))
              BINARY_OP               26 ([])
              CALL                     2
              GET_ITER
              CALL                     0
              CALL                     1
      L7:     TO_BOOL
              POP_JUMP_IF_FALSE       12 (to L8)
              NOT_TAKEN

 38           LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               5 ('B+ tree keys out of order')
              CALL                     1
              RAISE_VARARGS            1

 39   L8:     LOAD_FAST_BORROW         0 (cls)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 91 (kind, items)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 120 (prev, nxt)
              LOAD_FAST_BORROW         4 (lsn)
              CALL                     5
              RETURN_VALUE

Disassembly of <code object <genexpr> at 0x7db29d621a10, file "pydb_vm/index/node.py", line 37>:
  37           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                26 (to L3)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   18 (a, b)
               LOAD_FAST_BORROW         1 (a)
               LOAD_CONST               0 (slice(None, 2, None))
               BINARY_OP               26 ([])
               LOAD_FAST_BORROW         2 (b)
               LOAD_CONST               0 (slice(None, 2, None))
               BINARY_OP               26 ([])
               COMPARE_OP             172 (>=)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           28 (to L2)
       L3:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L4:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L4 -> L4 [0] lasti

Disassembly of <code object __annotate__ at 0x7db29d7cb340, file "pydb_vm/index/node.py", line 13>:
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

  15           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 0 (bytes)
               COPY                     2
               LOAD_CONST               1 ('kind')

  13           STORE_SUBSCR

  16           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 1 (list)
               COPY                     2
               LOAD_CONST               2 ('items')

  13           STORE_SUBSCR

  17           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 2 (int)
               COPY                     2
               LOAD_CONST               3 ('prev')

  13           STORE_SUBSCR

  18           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 2 (int)
               COPY                     2
               LOAD_CONST               4 ('next')

  13           STORE_SUBSCR

  19           LOAD_DEREF               1 (__classdict__)
               LOAD_FROM_DICT_OR_GLOBALS 2 (int)
               COPY                     2
               LOAD_CONST               5 ('lsn')

  13           STORE_SUBSCR
               RETURN_VALUE

```

### pydb_vm/io_layer/heap.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('An append-only heap of variable-length records in slotted pages.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           1
              LOAD_CONST               1 (('PAGE_HEADER', 'PAGE_SIZE', 'SLOT_SIZE', 'empty_page', 'insert_record', 'read_page_header'))
              IMPORT_NAME              1 (page)
              IMPORT_FROM              2 (PAGE_HEADER)
              STORE_NAME               2 (PAGE_HEADER)
              IMPORT_FROM              3 (PAGE_SIZE)
              STORE_NAME               3 (PAGE_SIZE)
              IMPORT_FROM              4 (SLOT_SIZE)
              STORE_NAME               4 (SLOT_SIZE)
              IMPORT_FROM              5 (empty_page)
              STORE_NAME               5 (empty_page)
              IMPORT_FROM              6 (insert_record)
              STORE_NAME               6 (insert_record)
              IMPORT_FROM              7 (read_page_header)
              STORE_NAME               7 (read_page_header)
              POP_TOP

  3           LOAD_SMALL_INT           1
              LOAD_CONST               2 (('read_record',))
              IMPORT_NAME              1 (page)
              IMPORT_FROM              8 (read_record)
              STORE_NAME               8 (read_record)
              POP_TOP

  4           LOAD_SMALL_INT           1
              LOAD_CONST               3 (('allocate_page', 'page_count', 'read_page', 'write_page'))
              IMPORT_NAME              9 (pager)
              IMPORT_FROM             10 (allocate_page)
              STORE_NAME              10 (allocate_page)
              IMPORT_FROM             11 (page_count)
              STORE_NAME              11 (page_count)
              IMPORT_FROM             12 (read_page)
              STORE_NAME              12 (read_page)
              IMPORT_FROM             13 (write_page)
              STORE_NAME              13 (write_page)
              POP_TOP

  7           LOAD_CONST               4 (<code object _load at 0x7db29d7fd6b0, file "pydb_vm/io_layer/heap.py", line 7>)
              MAKE_FUNCTION
              STORE_NAME              14 (_load)

 15           LOAD_CONST               5 (<code object __annotate__ at 0x7db29d7cbdf0, file "pydb_vm/io_layer/heap.py", line 15>)
              MAKE_FUNCTION
              LOAD_CONST               6 (<code object append_record at 0x4cfa590, file "pydb_vm/io_layer/heap.py", line 15>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              15 (append_record)

 34           LOAD_CONST               7 (<code object __annotate__ at 0x7db29e04ed30, file "pydb_vm/io_layer/heap.py", line 34>)
              MAKE_FUNCTION
              LOAD_CONST               8 (<code object scan_records at 0x7db29d62c030, file "pydb_vm/io_layer/heap.py", line 34>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              16 (scan_records)
              LOAD_CONST               9 (None)
              RETURN_VALUE

Disassembly of <code object _load at 0x7db29d7fd6b0, file "pydb_vm/io_layer/heap.py", line 7>:
  7           RESUME                   0

  8           LOAD_GLOBAL              1 (read_page + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (fd, page_id)
              CALL                     2
              STORE_FAST               2 (page)

  9           LOAD_GLOBAL              3 (read_page_header + NULL)
              LOAD_FAST_BORROW         2 (page)
              CALL                     1
              STORE_FAST               3 (header)

 10           LOAD_FAST_BORROW         3 (header)
              LOAD_ATTR                4 (page_id)
              LOAD_FAST_BORROW         1 (page_id)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 11           LOAD_GLOBAL              7 (ValueError + NULL)
              LOAD_CONST               0 ('heap page ID differs from its file position')
              CALL                     1
              RAISE_VARARGS            1

 12   L1:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (page, header)
              BUILD_TUPLE              2
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d7cbdf0, file "pydb_vm/io_layer/heap.py", line 15>:
 15           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('payload')
              LOAD_GLOBAL              2 (bytes)
              LOAD_CONST               3 ('return')
              LOAD_GLOBAL              4 (tuple)
              LOAD_GLOBAL              0 (int)
              LOAD_GLOBAL              0 (int)
              BUILD_TUPLE              2
              BINARY_OP               26 ([])
              BUILD_MAP                3
              RETURN_VALUE

Disassembly of <code object append_record at 0x4cfa590, file "pydb_vm/io_layer/heap.py", line 15>:
 15           RESUME                   0

 17           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         1 (payload)
              CALL                     1
              LOAD_GLOBAL              2 (SLOT_SIZE)
              BINARY_OP                0 (+)
              STORE_FAST               2 (required)

 18           LOAD_FAST_BORROW         2 (required)
              LOAD_GLOBAL              4 (PAGE_SIZE)
              LOAD_GLOBAL              6 (PAGE_HEADER)
              LOAD_ATTR                8 (size)
              BINARY_OP               10 (-)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 19           LOAD_GLOBAL             11 (ValueError + NULL)
              LOAD_CONST               1 ('payload exceeds the single-page record limit')
              CALL                     1
              RAISE_VARARGS            1

 20   L1:     LOAD_GLOBAL             13 (page_count + NULL)
              LOAD_FAST_BORROW         0 (fd)
              CALL                     1
              STORE_FAST               3 (count)

 21           LOAD_FAST_BORROW         3 (count)
              TO_BOOL
              POP_JUMP_IF_FALSE      127 (to L2)
              NOT_TAKEN

 22           LOAD_GLOBAL             15 (_load + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (fd, count)
              LOAD_SMALL_INT           1
              BINARY_OP               10 (-)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   69 (page, header)

 23           LOAD_FAST_BORROW_LOAD_FAST_BORROW 37 (required, header)
              LOAD_ATTR               16 (record_start)
              LOAD_GLOBAL              6 (PAGE_HEADER)
              LOAD_ATTR                8 (size)
              BINARY_OP               10 (-)
              LOAD_FAST_BORROW         5 (header)
              LOAD_ATTR               18 (slot_count)
              LOAD_GLOBAL              2 (SLOT_SIZE)
              BINARY_OP                5 (*)
              BINARY_OP               10 (-)
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       42 (to L2)
              NOT_TAKEN

 24           LOAD_GLOBAL             21 (insert_record + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 65 (page, payload)
              CALL                     2
              STORE_FAST               6 (slot)

 25           LOAD_GLOBAL             23 (write_page + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (fd, count)
              LOAD_SMALL_INT           1
              BINARY_OP               10 (-)
              LOAD_FAST_BORROW         4 (page)
              CALL                     3
              POP_TOP

 26           LOAD_FAST_BORROW         3 (count)
              LOAD_SMALL_INT           1
              BINARY_OP               10 (-)
              LOAD_FAST_BORROW         6 (slot)
              BUILD_TUPLE              2
              RETURN_VALUE

 27   L2:     LOAD_GLOBAL             25 (allocate_page + NULL)
              LOAD_FAST_BORROW         0 (fd)
              CALL                     1
              STORE_FAST               7 (page_id)

 28           LOAD_GLOBAL             27 (empty_page + NULL)
              LOAD_FAST_BORROW         7 (page_id)
              CALL                     1
              STORE_FAST               4 (page)

 29           LOAD_GLOBAL             21 (insert_record + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 65 (page, payload)
              CALL                     2
              STORE_FAST               6 (slot)

 30           LOAD_GLOBAL             23 (write_page + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 7 (fd, page_id)
              LOAD_FAST_BORROW         4 (page)
              CALL                     3
              POP_TOP

 31           LOAD_FAST_BORROW_LOAD_FAST_BORROW 118 (page_id, slot)
              BUILD_TUPLE              2
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29e04ed30, file "pydb_vm/io_layer/heap.py", line 34>:
 34           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              BUILD_MAP                1
              RETURN_VALUE

Disassembly of <code object scan_records at 0x7db29d62c030, file "pydb_vm/io_layer/heap.py", line 34>:
  34           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  36           LOAD_GLOBAL              1 (range + NULL)
               LOAD_GLOBAL              3 (page_count + NULL)
               LOAD_FAST_BORROW         0 (fd)
               CALL                     1
               CALL                     1
               GET_ITER
       L2:     FOR_ITER                57 (to L5)
               STORE_FAST               1 (page_id)

  37           LOAD_GLOBAL              5 (_load + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (fd, page_id)
               CALL                     2
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   35 (page, header)

  38           LOAD_GLOBAL              1 (range + NULL)
               LOAD_FAST_BORROW         3 (header)
               LOAD_ATTR                6 (slot_count)
               CALL                     1
               GET_ITER
       L3:     FOR_ITER                16 (to L4)
               STORE_FAST               4 (slot)

  39           LOAD_GLOBAL              9 (read_record + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (page, slot)
               CALL                     2
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           18 (to L3)

  38   L4:     END_FOR
               POP_ITER
               JUMP_BACKWARD           59 (to L2)

  36   L5:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L6:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L6 -> L6 [0] lasti

```

### pydb_vm/io_layer/heap_row.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Versioned heap envelopes; untagged slots preserve legacy payload bytes.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Struct',))
              IMPORT_NAME              1 (struct)
              IMPORT_FROM              2 (Struct)
              STORE_NAME               2 (Struct)
              POP_TOP

  4           LOAD_SMALL_INT           1
              LOAD_CONST               2 (('chain_chunks',))
              IMPORT_NAME              3 (overflow)
              IMPORT_FROM              4 (chain_chunks)
              STORE_NAME               4 (chain_chunks)
              POP_TOP

  5           LOAD_SMALL_INT           1
              LOAD_CONST               3 (('PAGE_HEADER', 'PAGE_SIZE', 'SLOT', 'empty_page', 'insert_record', 'read_page_header'))
              IMPORT_NAME              5 (page)
              IMPORT_FROM              6 (PAGE_HEADER)
              STORE_NAME               6 (PAGE_HEADER)
              IMPORT_FROM              7 (PAGE_SIZE)
              STORE_NAME               7 (PAGE_SIZE)
              IMPORT_FROM              8 (SLOT)
              STORE_NAME               8 (SLOT)
              IMPORT_FROM              9 (empty_page)
              STORE_NAME               9 (empty_page)
              IMPORT_FROM             10 (insert_record)
              STORE_NAME              10 (insert_record)
              IMPORT_FROM             11 (read_page_header)
              STORE_NAME              11 (read_page_header)
              POP_TOP

  7           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               4 ('<QQ')
              CALL                     1
              STORE_NAME              12 (VERSION)

  8           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               5 ('<IQ')
              CALL                     1
              STORE_NAME              13 (REFERENCE)

  9           LOAD_CONST              12 ((0, 4096, 32768, 16384))
              UNPACK_SEQUENCE          4
              STORE_NAME              14 (RAW)
              STORE_NAME              15 (INLINE)
              STORE_NAME              16 (POINTER)
              STORE_NAME              17 (DEAD)

 10           LOAD_CONST               6 (4095)
              STORE_NAME              18 (LENGTH)

 13           LOAD_CONST               7 (<code object entry at 0x4cfa590, file "pydb_vm/io_layer/heap_row.py", line 13>)
              MAKE_FUNCTION
              STORE_NAME              19 (entry)

 26           LOAD_CONST               8 (<code object put at 0x7db29dfe77e0, file "pydb_vm/io_layer/heap_row.py", line 26>)
              MAKE_FUNCTION
              STORE_NAME              20 (put)

 34           LOAD_CONST               9 (<code object row_at at 0x4ba0220, file "pydb_vm/io_layer/heap_row.py", line 34>)
              MAKE_FUNCTION
              STORE_NAME              21 (row_at)

 56           LOAD_CONST              10 (<code object tombstone at 0x4b9cd80, file "pydb_vm/io_layer/heap_row.py", line 56>)
              MAKE_FUNCTION
              STORE_NAME              22 (tombstone)
              LOAD_CONST              11 (None)
              RETURN_VALUE

Disassembly of <code object entry at 0x4cfa590, file "pydb_vm/io_layer/heap_row.py", line 13>:
 13           RESUME                   0

 14           LOAD_GLOBAL              1 (read_page_header + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              STORE_FAST               2 (header)

 15           LOAD_SMALL_INT           0
              LOAD_FAST                1 (slot)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       18 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR                2 (slot_count)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L2)
      L1:     POP_TOP

 16   L2:     LOAD_GLOBAL              5 (IndexError + NULL)
              LOAD_CONST               1 ('slot number outside the directory')
              CALL                     1
              RAISE_VARARGS            1

 17   L3:     LOAD_GLOBAL              6 (SLOT)
              LOAD_ATTR                8 (unpack_from)
              PUSH_NULL
              LOAD_FAST_BORROW         0 (page)
              LOAD_GLOBAL             10 (PAGE_HEADER)
              LOAD_ATTR               12 (size)
              LOAD_FAST_BORROW         1 (slot)
              LOAD_GLOBAL              6 (SLOT)
              LOAD_ATTR               12 (size)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   52 (offset, word)

 18           LOAD_FAST_BORROW         4 (word)
              LOAD_GLOBAL             14 (LENGTH)
              UNARY_INVERT
              BINARY_OP                1 (&)
              LOAD_FAST_BORROW         4 (word)
              LOAD_GLOBAL             14 (LENGTH)
              BINARY_OP                1 (&)
              STORE_FAST_STORE_FAST  101 (length, kind)

 19           LOAD_FAST_BORROW         5 (kind)
              LOAD_GLOBAL             16 (RAW)
              LOAD_GLOBAL             18 (INLINE)
              LOAD_GLOBAL             20 (POINTER)
              LOAD_GLOBAL             22 (DEAD)
              BUILD_TUPLE              4
              CONTAINS_OP              1 (not in)
              POP_JUMP_IF_FALSE       12 (to L4)
              NOT_TAKEN

 20           LOAD_GLOBAL             25 (ValueError + NULL)
              LOAD_CONST               2 ('unknown heap slot type')
              CALL                     1
              RAISE_VARARGS            1

 21   L4:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (offset, header)
              LOAD_ATTR               26 (record_start)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        18 (to L5)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 54 (offset, length)
              BINARY_OP                0 (+)
              LOAD_GLOBAL             28 (PAGE_SIZE)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L6)
              NOT_TAKEN

 22   L5:     LOAD_GLOBAL             25 (ValueError + NULL)
              LOAD_CONST               3 ('heap slot points outside record area')
              CALL                     1
              RAISE_VARARGS            1

 23   L6:     LOAD_FAST_BORROW         5 (kind)
              LOAD_GLOBAL             31 (bytes + NULL)
              LOAD_GLOBAL             33 (memoryview + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 51 (offset, offset)
              LOAD_FAST_BORROW         6 (length)
              BINARY_OP                0 (+)
              BINARY_SLICE
              CALL                     1
              BUILD_TUPLE              2
              RETURN_VALUE

Disassembly of <code object put at 0x7db29dfe77e0, file "pydb_vm/io_layer/heap_row.py", line 26>:
 26           RESUME                   0

 27           LOAD_GLOBAL              1 (insert_record + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 2 (page, data)
              CALL                     2
              STORE_FAST               3 (slot)

 28           LOAD_GLOBAL              2 (PAGE_HEADER)
              LOAD_ATTR                4 (size)
              LOAD_FAST_BORROW         3 (slot)
              LOAD_GLOBAL              6 (SLOT)
              LOAD_ATTR                4 (size)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               4 (pos)

 29           LOAD_GLOBAL              6 (SLOT)
              LOAD_ATTR                8 (unpack_from)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 4 (page, pos)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   86 (offset, length)

 30           LOAD_GLOBAL              6 (SLOT)
              LOAD_ATTR               10 (pack_into)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 4 (page, pos)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 81 (offset, kind)
              LOAD_FAST_BORROW         6 (length)
              BINARY_OP                7 (|)
              CALL                     4
              POP_TOP

 31           LOAD_FAST_BORROW         3 (slot)
              RETURN_VALUE

Disassembly of <code object row_at at 0x4ba0220, file "pydb_vm/io_layer/heap_row.py", line 34>:
 34           RESUME                   0

 35           LOAD_GLOBAL              1 (entry + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, slot)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   52 (kind, data)

 36           LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL              2 (RAW)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN

 37           LOAD_FAST_BORROW         4 (data)
              RETURN_VALUE

 38   L1:     LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL              4 (DEAD)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        3 (to L2)
              NOT_TAKEN

 39           LOAD_CONST               0 (None)
              RETURN_VALUE

 40   L2:     LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         4 (data)
              CALL                     1
              LOAD_GLOBAL              8 (VERSION)
              LOAD_ATTR               10 (size)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

 41           LOAD_GLOBAL             13 (ValueError + NULL)
              LOAD_CONST               1 ('short tuple version')
              CALL                     1
              RAISE_VARARGS            1

 42   L3:     LOAD_GLOBAL              8 (VERSION)
              LOAD_ATTR               15 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         4 (data)
              CALL                     1
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   86 (xmin, xmax)

 43           LOAD_FAST_BORROW         5 (xmin)
              TO_BOOL
              POP_JUMP_IF_FALSE       15 (to L4)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (xmax)
              TO_BOOL
              POP_JUMP_IF_FALSE       18 (to L5)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 101 (xmax, xmin)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       12 (to L5)
              NOT_TAKEN

 44   L4:     LOAD_GLOBAL             13 (ValueError + NULL)
              LOAD_CONST               2 ('invalid tuple version')
              CALL                     1
              RAISE_VARARGS            1

 45   L5:     LOAD_GLOBAL             17 (getattr + NULL)
              LOAD_FAST_BORROW         0 (view)
              LOAD_CONST               3 ('txid')
              LOAD_FAST_BORROW         0 (view)
              LOAD_ATTR               18 (lsn)
              CALL                     3
              STORE_FAST               7 (visible_lsn)

 46           LOAD_FAST_BORROW_LOAD_FAST_BORROW 87 (xmin, visible_lsn)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_TRUE        15 (to L6)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (xmax)
              TO_BOOL
              POP_JUMP_IF_FALSE        9 (to L7)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 103 (xmax, visible_lsn)
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE        3 (to L7)
              NOT_TAKEN

 47   L6:     LOAD_CONST               0 (None)
              RETURN_VALUE

 48   L7:     LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL             20 (INLINE)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       20 (to L8)
              NOT_TAKEN

 49           LOAD_FAST_BORROW         4 (data)
              LOAD_GLOBAL              8 (VERSION)
              LOAD_ATTR               10 (size)
              LOAD_CONST               0 (None)
              BINARY_SLICE
              RETURN_VALUE

 50   L8:     LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         4 (data)
              CALL                     1
              LOAD_GLOBAL              8 (VERSION)
              LOAD_ATTR               10 (size)
              LOAD_GLOBAL             22 (REFERENCE)
              LOAD_ATTR               10 (size)
              BINARY_OP                0 (+)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L9)
              NOT_TAKEN

 51           LOAD_GLOBAL             13 (ValueError + NULL)
              LOAD_CONST               4 ('invalid overflow reference')
              CALL                     1
              RAISE_VARARGS            1

 52   L9:     LOAD_GLOBAL             22 (REFERENCE)
              LOAD_ATTR               15 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         4 (data)
              LOAD_GLOBAL              8 (VERSION)
              LOAD_ATTR               10 (size)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  137 (first, total)

 53           LOAD_CONST               5 (b'')
              LOAD_ATTR               25 (join + NULL|self)
              LOAD_GLOBAL             27 (chain_chunks + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 137 (first, total)
              LOAD_FAST_BORROW         0 (view)
              LOAD_ATTR               28 (read)
              LOAD_FAST_BORROW         0 (view)
              LOAD_ATTR               30 (page_count)
              CALL                     4
              CALL                     1
              RETURN_VALUE

Disassembly of <code object tombstone at 0x4b9cd80, file "pydb_vm/io_layer/heap_row.py", line 56>:
 56           RESUME                   0

 58           LOAD_GLOBAL              1 (entry + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (page, slot)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   52 (kind, deleted)

 59           LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL              2 (DEAD)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 60           LOAD_GLOBAL              5 (KeyError + NULL)
              LOAD_CONST               1 ('record was already deleted')
              CALL                     1
              RAISE_VARARGS            1

 61   L1:     LOAD_GLOBAL              7 (read_page_header + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              STORE_FAST               5 (header)

 62           LOAD_GLOBAL              9 (empty_page + NULL)
              LOAD_FAST_BORROW         5 (header)
              LOAD_ATTR               10 (page_id)
              CALL                     1
              STORE_FAST               6 (compact)

 63           LOAD_FAST_BORROW         0 (page)
              LOAD_CONST               2 (slice(4, 12, None))
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         6 (compact)
              LOAD_CONST               2 (slice(4, 12, None))
              STORE_SUBSCR

 64           LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL             12 (RAW)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        4 (to L2)
              NOT_TAKEN

 65           LOAD_CONST               3 (b'')
              STORE_FAST               7 (marker)
              JUMP_FORWARD            85 (to L4)

 67   L2:     LOAD_GLOBAL             15 (len + NULL)
              LOAD_FAST_BORROW         4 (deleted)
              CALL                     1
              LOAD_GLOBAL             16 (VERSION)
              LOAD_ATTR               18 (size)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

 68           LOAD_GLOBAL             21 (ValueError + NULL)
              LOAD_CONST               4 ('short tuple version')
              CALL                     1
              RAISE_VARARGS            1

 69   L3:     LOAD_GLOBAL             16 (VERSION)
              LOAD_ATTR               23 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         4 (deleted)
              CALL                     1
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  137 (xmin, _)

 70           LOAD_GLOBAL             16 (VERSION)
              LOAD_ATTR               25 (pack + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 130 (xmin, xmax)
              CALL                     2
              STORE_FAST               7 (marker)

 71   L4:     LOAD_GLOBAL             27 (range + NULL)
              LOAD_FAST_BORROW         5 (header)
              LOAD_ATTR               28 (slot_count)
              CALL                     1
              GET_ITER
      L5:     FOR_ITER                42 (to L8)
              STORE_FAST              10 (i)

 72           LOAD_FAST_BORROW_LOAD_FAST_BORROW 161 (i, slot)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        9 (to L6)
              NOT_TAKEN
              LOAD_GLOBAL              2 (DEAD)
              LOAD_FAST_BORROW         7 (marker)
              BUILD_TUPLE              2
              JUMP_FORWARD            10 (to L7)
      L6:     LOAD_GLOBAL              1 (entry + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 10 (page, i)
              CALL                     2
      L7:     UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  188 (other_kind, data)

 73           LOAD_GLOBAL             31 (put + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 107 (compact, other_kind)
              LOAD_FAST_BORROW        12 (data)
              CALL                     3
              POP_TOP
              JUMP_BACKWARD           44 (to L5)

 71   L8:     END_FOR
              POP_ITER

 74           LOAD_FAST_BORROW         6 (compact)
              RETURN_VALUE

```

### pydb_vm/io_layer/overflow.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Linked overflow pages for payloads larger than a slotted page.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Struct',))
              IMPORT_NAME              1 (struct)
              IMPORT_FROM              2 (Struct)
              STORE_NAME               2 (Struct)
              POP_TOP

  4           LOAD_SMALL_INT           1
              LOAD_CONST               2 (('PAGE_SIZE',))
              IMPORT_NAME              3 (page)
              IMPORT_FROM              4 (PAGE_SIZE)
              STORE_NAME               4 (PAGE_SIZE)
              POP_TOP

  6           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               3 ('<IQ4sQH')
              CALL                     1
              STORE_NAME               5 (CHUNK)

  7           LOAD_CONST               4 (b'OVF1')
              STORE_NAME               6 (TAG)

  8           LOAD_CONST              10 (4294967296)
              STORE_NAME               7 (END)

  9           LOAD_NAME                4 (PAGE_SIZE)
              LOAD_NAME                5 (CHUNK)
              LOAD_ATTR               16 (size)
              BINARY_OP               10 (-)
              STORE_NAME               9 (CAPACITY)

 12           LOAD_CONST               5 (<code object overflow_page at 0x4cfa590, file "pydb_vm/io_layer/overflow.py", line 12>)
              MAKE_FUNCTION
              STORE_NAME              10 (overflow_page)

 24           LOAD_CONST               6 (<code object read_chunk at 0x4ce71e0, file "pydb_vm/io_layer/overflow.py", line 24>)
              MAKE_FUNCTION
              STORE_NAME              11 (read_chunk)

 35           LOAD_CONST               7 (<code object chain_pages at 0x4b9cd80, file "pydb_vm/io_layer/overflow.py", line 35>)
              MAKE_FUNCTION
              STORE_NAME              12 (chain_pages)

 56           LOAD_CONST               8 (<code object chain_chunks at 0x7db29d736bc0, file "pydb_vm/io_layer/overflow.py", line 56>)
              MAKE_FUNCTION
              STORE_NAME              13 (chain_chunks)
              LOAD_CONST               9 (None)
              RETURN_VALUE

Disassembly of <code object overflow_page at 0x4cfa590, file "pydb_vm/io_layer/overflow.py", line 12>:
 12            RESUME                   0

 13            LOAD_FAST_BORROW         1 (following)
               POP_JUMP_IF_NOT_NONE     7 (to L1)
               NOT_TAKEN
               LOAD_GLOBAL              0 (END)
               JUMP_FORWARD             1 (to L2)
       L1:     LOAD_FAST                1 (following)
       L2:     STORE_FAST               3 (link)

 14            LOAD_SMALL_INT           0
               LOAD_FAST                0 (page_id)
               SWAP                     2
               COPY                     2
               COMPARE_OP              58 (bool(<=))
               POP_JUMP_IF_FALSE       12 (to L3)
               NOT_TAKEN
               LOAD_GLOBAL              0 (END)
               COMPARE_OP              18 (bool(<))
               POP_JUMP_IF_FALSE       36 (to L7)
               NOT_TAKEN
               JUMP_FORWARD             2 (to L4)
       L3:     POP_TOP
               JUMP_FORWARD            32 (to L7)
       L4:     LOAD_FAST_BORROW         1 (following)
               POP_JUMP_IF_NONE        23 (to L6)
               NOT_TAKEN
               LOAD_SMALL_INT           0
               LOAD_FAST                3 (link)
               SWAP                     2
               COPY                     2
               COMPARE_OP              58 (bool(<=))
               POP_JUMP_IF_FALSE       12 (to L5)
               NOT_TAKEN
               LOAD_GLOBAL              0 (END)
               COMPARE_OP              18 (bool(<))
               POP_JUMP_IF_FALSE       10 (to L7)
               NOT_TAKEN
               JUMP_FORWARD             2 (to L6)
       L5:     POP_TOP
               JUMP_FORWARD             6 (to L7)
       L6:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 48 (link, page_id)
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE       12 (to L8)
               NOT_TAKEN

 15    L7:     LOAD_GLOBAL              3 (ValueError + NULL)
               LOAD_CONST               1 ('invalid overflow page link')
               CALL                     1
               RAISE_VARARGS            1

 16    L8:     LOAD_SMALL_INT           0
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         2 (data)
               CALL                     1
               SWAP                     2
               COPY                     2
               COMPARE_OP              18 (bool(<))
               POP_JUMP_IF_FALSE       12 (to L9)
               NOT_TAKEN
               LOAD_GLOBAL              6 (CAPACITY)
               COMPARE_OP              58 (bool(<=))
               POP_JUMP_IF_FALSE       35 (to L11)
               NOT_TAKEN
               JUMP_FORWARD             2 (to L10)
       L9:     POP_TOP
               JUMP_FORWARD            31 (to L11)
      L10:     LOAD_FAST_BORROW         3 (link)
               LOAD_GLOBAL              0 (END)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_FALSE       32 (to L12)
               NOT_TAKEN
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         2 (data)
               CALL                     1
               LOAD_GLOBAL              6 (CAPACITY)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_FALSE       12 (to L12)
               NOT_TAKEN

 17   L11:     LOAD_GLOBAL              3 (ValueError + NULL)
               LOAD_CONST               2 ('invalid overflow chunk length')
               CALL                     1
               RAISE_VARARGS            1

 18   L12:     LOAD_GLOBAL              9 (bytearray + NULL)
               LOAD_GLOBAL             10 (PAGE_SIZE)
               CALL                     1
               STORE_FAST               4 (page)

 19            LOAD_GLOBAL             12 (CHUNK)
               LOAD_ATTR               15 (pack_into + NULL|self)
               LOAD_FAST_BORROW         4 (page)
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         0 (page_id)
               LOAD_SMALL_INT           0
               LOAD_GLOBAL             16 (TAG)
               LOAD_FAST_BORROW         3 (link)
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         2 (data)
               CALL                     1
               CALL                     7
               POP_TOP

 20            LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (data, page)
               LOAD_GLOBAL             12 (CHUNK)
               LOAD_ATTR               18 (size)
               LOAD_GLOBAL             12 (CHUNK)
               LOAD_ATTR               18 (size)
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         2 (data)
               CALL                     1
               BINARY_OP                0 (+)
               STORE_SLICE

 21            LOAD_FAST_BORROW         4 (page)
               RETURN_VALUE

Disassembly of <code object read_chunk at 0x4ce71e0, file "pydb_vm/io_layer/overflow.py", line 24>:
 24           RESUME                   0

 25           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              LOAD_GLOBAL              2 (PAGE_SIZE)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 26           LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               0 ('short overflow page')
              CALL                     1
              RAISE_VARARGS            1

 27   L1:     LOAD_GLOBAL              6 (CHUNK)
              LOAD_ATTR                9 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              UNPACK_SEQUENCE          5
              STORE_FAST_STORE_FAST   35 (identity, _)
              STORE_FAST_STORE_FAST   69 (tag, link)
              STORE_FAST               6 (length)

 28           LOAD_FAST_BORROW_LOAD_FAST_BORROW 33 (identity, page_id)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        29 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW         4 (tag)
              LOAD_GLOBAL             10 (TAG)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        18 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW         5 (link)
              LOAD_GLOBAL             12 (END)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_TRUE         7 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 81 (link, page_id)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

 29   L2:     LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               1 ('invalid overflow page header')
              CALL                     1
              RAISE_VARARGS            1

 30   L3:     LOAD_SMALL_INT           0
              LOAD_FAST                6 (length)
              SWAP                     2
              COPY                     2
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       12 (to L4)
              NOT_TAKEN
              LOAD_GLOBAL             14 (CAPACITY)
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       26 (to L6)
              NOT_TAKEN
              JUMP_FORWARD             2 (to L5)
      L4:     POP_TOP
              JUMP_FORWARD            22 (to L6)
      L5:     LOAD_FAST_BORROW         5 (link)
              LOAD_GLOBAL             12 (END)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       23 (to L7)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (length)
              LOAD_GLOBAL             14 (CAPACITY)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L7)
              NOT_TAKEN

 31   L6:     LOAD_GLOBAL              5 (ValueError + NULL)
              LOAD_CONST               2 ('invalid overflow chunk length')
              CALL                     1
              RAISE_VARARGS            1

 32   L7:     LOAD_FAST_BORROW         5 (link)
              LOAD_GLOBAL             12 (END)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        3 (to L8)
              NOT_TAKEN
              LOAD_CONST               3 (None)
              JUMP_FORWARD             1 (to L9)
      L8:     LOAD_FAST                5 (link)
      L9:     LOAD_GLOBAL             17 (bytes + NULL)
              LOAD_GLOBAL             19 (memoryview + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              LOAD_GLOBAL              6 (CHUNK)
              LOAD_ATTR               20 (size)
              LOAD_GLOBAL              6 (CHUNK)
              LOAD_ATTR               20 (size)
              LOAD_FAST_BORROW         6 (length)
              BINARY_OP                0 (+)
              BINARY_SLICE
              CALL                     1
              BUILD_TUPLE              2
              RETURN_VALUE

Disassembly of <code object chain_pages at 0x4b9cd80, file "pydb_vm/io_layer/overflow.py", line 35>:
  35            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  37            LOAD_FAST_BORROW         1 (total)
                LOAD_GLOBAL              0 (CAPACITY)
                BINARY_OP                0 (+)
                LOAD_SMALL_INT           1
                BINARY_OP               10 (-)
                LOAD_GLOBAL              0 (CAPACITY)
                BINARY_OP                2 (//)
                STORE_FAST               4 (needed)

  38            LOAD_SMALL_INT           0
                LOAD_FAST                4 (needed)
                SWAP                     2
                COPY                     2
                COMPARE_OP              18 (bool(<))
                POP_JUMP_IF_FALSE        8 (to L2)
                NOT_TAKEN
                LOAD_FAST_BORROW         3 (page_count)
                COMPARE_OP              58 (bool(<=))
                POP_JUMP_IF_TRUE        14 (to L4)
                NOT_TAKEN
                JUMP_FORWARD             1 (to L3)
        L2:     POP_TOP

  39    L3:     LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               1 ('overflow length exceeds available pages')
                CALL                     1
                RAISE_VARARGS            1

  40    L4:     LOAD_GLOBAL              5 (set + NULL)
                CALL                     0
                STORE_FAST               5 (seen)

  41            LOAD_FAST_LOAD_FAST      1 (first, total)
                STORE_FAST_STORE_FAST  118 (remaining, number)

  42    L5:     LOAD_FAST_BORROW         6 (number)
                POP_JUMP_IF_NONE       164 (to L12)
                NOT_TAKEN

  43            LOAD_SMALL_INT           0
                LOAD_FAST                6 (number)
                SWAP                     2
                COPY                     2
                COMPARE_OP              58 (bool(<=))
                POP_JUMP_IF_FALSE        8 (to L6)
                NOT_TAKEN
                LOAD_FAST_BORROW         3 (page_count)
                COMPARE_OP              18 (bool(<))
                POP_JUMP_IF_FALSE       10 (to L8)
                NOT_TAKEN
                JUMP_FORWARD             2 (to L7)
        L6:     POP_TOP
                JUMP_FORWARD             6 (to L8)
        L7:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 101 (number, seen)
                CONTAINS_OP              0 (in)
                POP_JUMP_IF_FALSE       12 (to L9)
                NOT_TAKEN

  44    L8:     LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               3 ('invalid or cyclic overflow chain')
                CALL                     1
                RAISE_VARARGS            1

  45    L9:     LOAD_FAST_BORROW         5 (seen)
                LOAD_ATTR                7 (add + NULL|self)
                LOAD_FAST_BORROW         6 (number)
                CALL                     1
                POP_TOP

  46            LOAD_FAST                6 (number)
                STORE_FAST               8 (current)

  47            LOAD_GLOBAL              9 (read_chunk + NULL)
                LOAD_FAST_BORROW         2 (read)
                PUSH_NULL
                LOAD_FAST_BORROW         6 (number)
                CALL                     1
                LOAD_FAST_BORROW         6 (number)
                CALL                     2
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST  105 (number, chunk)

  48            LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         9 (chunk)
                CALL                     1
                LOAD_GLOBAL             13 (min + NULL)
                LOAD_GLOBAL              0 (CAPACITY)
                LOAD_FAST_BORROW         7 (remaining)
                CALL                     2
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L10)
                NOT_TAKEN

  49            LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               4 ('overflow chunk disagrees with record length')
                CALL                     1
                RAISE_VARARGS            1

  50   L10:     LOAD_FAST_BORROW         7 (remaining)
                LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         9 (chunk)
                CALL                     1
                BINARY_OP               23 (-=)
                STORE_FAST               7 (remaining)

  51            LOAD_FAST_BORROW         6 (number)
                LOAD_CONST               2 (None)
                IS_OP                    0 (is)
                LOAD_FAST_BORROW         7 (remaining)
                LOAD_SMALL_INT           0
                COMPARE_OP              72 (==)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L11)
                NOT_TAKEN

  52            LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               5 ('overflow chain ended at the wrong position')
                CALL                     1
                RAISE_VARARGS            1

  53   L11:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 137 (current, chunk)
                BUILD_TUPLE              2
                YIELD_VALUE              0
                RESUME                   5
                POP_TOP
                JUMP_BACKWARD          167 (to L5)

  42   L12:     LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L13:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L13 -> L13 [0] lasti

Disassembly of <code object chain_chunks at 0x7db29d736bc0, file "pydb_vm/io_layer/overflow.py", line 56>:
  56           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  57           LOAD_GLOBAL              1 (chain_pages + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (first, total)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (read, page_count)
               CALL                     4
               GET_ITER
       L2:     FOR_ITER                 9 (to L3)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   69 (_, chunk)

  58           LOAD_FAST_BORROW         5 (chunk)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           11 (to L2)

  57   L3:     END_FOR
               POP_ITER
               LOAD_CONST               0 (None)
               RETURN_VALUE

  --   L4:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L4 -> L4 [0] lasti

```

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
              LOAD_CONST               6 (<code object PageHeader at 0x7db29e04ed30, file "pydb_vm/io_layer/page.py", line 14>)
              MAKE_FUNCTION
              LOAD_CONST               7 ('PageHeader')
              LOAD_NAME                4 (NamedTuple)
              CALL                     3
              STORE_NAME              10 (PageHeader)

 21           LOAD_CONST               8 (<code object __annotate__ at 0x7db29d7ea230, file "pydb_vm/io_layer/page.py", line 21>)
              MAKE_FUNCTION
              LOAD_CONST               9 (<code object empty_page at 0x7db29d78bc90, file "pydb_vm/io_layer/page.py", line 21>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              11 (empty_page)

 30           LOAD_CONST              10 (<code object __annotate__ at 0x7db29d7cfe10, file "pydb_vm/io_layer/page.py", line 30>)
              MAKE_FUNCTION
              LOAD_CONST              11 (<code object read_page_header at 0x4b953b0, file "pydb_vm/io_layer/page.py", line 30>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              12 (read_page_header)

 44           LOAD_CONST              12 (<code object __annotate__ at 0x7db29d736bc0, file "pydb_vm/io_layer/page.py", line 44>)
              MAKE_FUNCTION
              LOAD_CONST              13 (<code object insert_record at 0x4beb4e0, file "pydb_vm/io_layer/page.py", line 44>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              13 (insert_record)

 65           LOAD_CONST              14 (<code object __annotate__ at 0x7db29d7cb340, file "pydb_vm/io_layer/page.py", line 65>)
              MAKE_FUNCTION
              LOAD_CONST              15 (<code object read_record at 0x4b9fd80, file "pydb_vm/io_layer/page.py", line 65>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              14 (read_record)
              LOAD_CONST              16 (None)
              RETURN_VALUE

Disassembly of <code object PageHeader at 0x7db29e04ed30, file "pydb_vm/io_layer/page.py", line 14>:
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
               LOAD_CONST               1 (<code object __annotate__ at 0x7db29d6221f0, file "pydb_vm/io_layer/page.py", line 14>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_NAME               4 (__annotate_func__)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d6221f0, file "pydb_vm/io_layer/page.py", line 14>:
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

Disassembly of <code object __annotate__ at 0x7db29d7ea230, file "pydb_vm/io_layer/page.py", line 21>:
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

Disassembly of <code object empty_page at 0x7db29d78bc90, file "pydb_vm/io_layer/page.py", line 21>:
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

Disassembly of <code object __annotate__ at 0x7db29d7cfe10, file "pydb_vm/io_layer/page.py", line 30>:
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

Disassembly of <code object read_page_header at 0x4b953b0, file "pydb_vm/io_layer/page.py", line 30>:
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

Disassembly of <code object __annotate__ at 0x7db29d736bc0, file "pydb_vm/io_layer/page.py", line 44>:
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

Disassembly of <code object insert_record at 0x4beb4e0, file "pydb_vm/io_layer/page.py", line 44>:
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

Disassembly of <code object __annotate__ at 0x7db29d7cb340, file "pydb_vm/io_layer/page.py", line 65>:
 65           RESUME                   0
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
              LOAD_CONST               2 ('slot_number')
              LOAD_GLOBAL              4 (int)
              LOAD_CONST               3 ('return')
              LOAD_GLOBAL              0 (bytes)
              BUILD_MAP                3
              RETURN_VALUE

Disassembly of <code object read_record at 0x4b9fd80, file "pydb_vm/io_layer/page.py", line 65>:
 65           RESUME                   0

 67           LOAD_GLOBAL              1 (read_page_header + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              STORE_FAST               2 (header)

 68           LOAD_SMALL_INT           0
              LOAD_FAST                1 (slot_number)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       18 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         2 (header)
              LOAD_ATTR                2 (slot_count)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L2)
      L1:     POP_TOP

 69   L2:     LOAD_GLOBAL              5 (IndexError + NULL)
              LOAD_CONST               1 ('slot number outside the directory')
              CALL                     1
              RAISE_VARARGS            1

 70   L3:     LOAD_GLOBAL              6 (PAGE_HEADER)
              LOAD_ATTR                8 (size)
              LOAD_FAST_BORROW         1 (slot_number)
              LOAD_GLOBAL             10 (SLOT_SIZE)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               3 (slot_offset)

 71           LOAD_GLOBAL             12 (SLOT)
              LOAD_ATTR               15 (unpack_from + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (page, slot_offset)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   69 (offset, length)

 72           LOAD_FAST_BORROW_LOAD_FAST_BORROW 69 (offset, length)
              BINARY_OP                0 (+)
              STORE_FAST               6 (end)

 73           LOAD_FAST_BORROW_LOAD_FAST_BORROW 66 (offset, header)
              LOAD_ATTR               16 (record_start)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        12 (to L4)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (end)
              LOAD_GLOBAL             18 (PAGE_SIZE)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L5)
              NOT_TAKEN

 74   L4:     LOAD_GLOBAL             21 (ValueError + NULL)
              LOAD_CONST               2 ('slot points outside the record area')
              CALL                     1
              RAISE_VARARGS            1

 75   L5:     LOAD_GLOBAL             23 (bytes + NULL)
              LOAD_GLOBAL             25 (memoryview + NULL)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 70 (offset, end)
              BINARY_SLICE
              CALL                     1
              RETURN_VALUE

```

### pydb_vm/io_layer/pager.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Exact positional I/O for fixed-size database pages.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('contextmanager',))
              IMPORT_NAME              1 (contextlib)
              IMPORT_FROM              2 (contextmanager)
              STORE_NAME               2 (contextmanager)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              3 (fcntl)
              STORE_NAME               3 (fcntl)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              4 (os)
              STORE_NAME               4 (os)

  7           LOAD_SMALL_INT           1
              LOAD_CONST               3 (('PAGE_SIZE', 'empty_page'))
              IMPORT_NAME              5 (page)
              IMPORT_FROM              6 (PAGE_SIZE)
              STORE_NAME               6 (PAGE_SIZE)
              IMPORT_FROM              7 (empty_page)
              STORE_NAME               7 (empty_page)
              POP_TOP

 10           LOAD_CONST               4 (<code object __annotate__ at 0x7db29e04ed30, file "pydb_vm/io_layer/pager.py", line 10>)
              MAKE_FUNCTION
              LOAD_CONST               5 (<code object page_offset at 0x7db29d7cb340, file "pydb_vm/io_layer/pager.py", line 10>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME               8 (page_offset)

 16           LOAD_CONST               6 (<code object __annotate__ at 0x7db29d736bc0, file "pydb_vm/io_layer/pager.py", line 16>)
              MAKE_FUNCTION
              LOAD_CONST               7 (<code object read_page at 0x4cd5600, file "pydb_vm/io_layer/pager.py", line 16>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME               9 (read_page)

 31           LOAD_CONST               8 (<code object __annotate__ at 0x7db29d7cbdf0, file "pydb_vm/io_layer/pager.py", line 31>)
              MAKE_FUNCTION
              LOAD_CONST               9 (<code object write_page at 0x4c51ff0, file "pydb_vm/io_layer/pager.py", line 31>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              10 (write_page)

 48           LOAD_NAME                2 (contextmanager)

 49           LOAD_CONST              10 ('writable')
              LOAD_CONST              11 (False)
              BUILD_MAP                1
              LOAD_CONST              12 (<code object open_page_file at 0x4ca0d00, file "pydb_vm/io_layer/pager.py", line 48>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE   2 (kwdefaults)

 48           CALL                     0

 49           STORE_NAME              11 (open_page_file)

 61           LOAD_CONST              13 (<code object __annotate__ at 0x7db29d7ea230, file "pydb_vm/io_layer/pager.py", line 61>)
              MAKE_FUNCTION
              LOAD_CONST              14 (<code object page_count at 0x7db29d78bc90, file "pydb_vm/io_layer/pager.py", line 61>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              12 (page_count)

 69           LOAD_CONST              15 (<code object __annotate__ at 0x7db29d7eb430, file "pydb_vm/io_layer/pager.py", line 69>)
              MAKE_FUNCTION
              LOAD_CONST              16 (<code object allocate_page at 0x7db29d62c030, file "pydb_vm/io_layer/pager.py", line 69>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              13 (allocate_page)
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29e04ed30, file "pydb_vm/io_layer/pager.py", line 10>:
 10           RESUME                   0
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
              LOAD_GLOBAL              0 (int)
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object page_offset at 0x7db29d7cb340, file "pydb_vm/io_layer/pager.py", line 10>:
 10           RESUME                   0

 11           LOAD_SMALL_INT           0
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

 12   L2:     LOAD_GLOBAL              1 (ValueError + NULL)
              LOAD_CONST               1 ('page ID must fit in an unsigned 32-bit field')
              CALL                     1
              RAISE_VARARGS            1

 13   L3:     LOAD_FAST_BORROW         0 (page_id)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              BINARY_OP                5 (*)
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d736bc0, file "pydb_vm/io_layer/pager.py", line 16>:
 16           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('page_id')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               3 ('return')
              LOAD_GLOBAL              2 (bytearray)
              BUILD_MAP                3
              RETURN_VALUE

Disassembly of <code object read_page at 0x4cd5600, file "pydb_vm/io_layer/pager.py", line 16>:
  16           RESUME                   0

  18           LOAD_GLOBAL              1 (page_offset + NULL)
               LOAD_FAST_BORROW         1 (page_id)
               CALL                     1
               STORE_FAST               2 (start)

  19           LOAD_GLOBAL              3 (bytearray + NULL)
               CALL                     0
               STORE_FAST               3 (page)

  20   L1:     LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         3 (page)
               CALL                     1
               LOAD_GLOBAL              6 (PAGE_SIZE)
               COMPARE_OP              18 (bool(<))
               POP_JUMP_IF_FALSE      116 (to L5)
               NOT_TAKEN

  21           NOP

  22   L2:     LOAD_GLOBAL              8 (os)
               LOAD_ATTR               10 (pread)
               PUSH_NULL
               LOAD_FAST_BORROW         0 (fd)
               LOAD_GLOBAL              6 (PAGE_SIZE)
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         3 (page)
               CALL                     1
               BINARY_OP               10 (-)
               LOAD_FAST_BORROW         2 (start)
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST_BORROW         3 (page)
               CALL                     1
               BINARY_OP                0 (+)
               CALL                     3
               STORE_FAST               4 (chunk)

  25   L3:     LOAD_FAST                4 (chunk)
               TO_BOOL
               POP_JUMP_IF_TRUE        28 (to L4)
               NOT_TAKEN

  26           LOAD_GLOBAL             15 (EOFError + NULL)
               LOAD_CONST               1 ('incomplete page ')
               LOAD_FAST                1 (page_id)
               FORMAT_SIMPLE
               LOAD_CONST               2 (': ')
               LOAD_GLOBAL              5 (len + NULL)
               LOAD_FAST                3 (page)
               CALL                     1
               FORMAT_SIMPLE
               LOAD_CONST               3 (' bytes available')
               BUILD_STRING             5
               CALL                     1
               RAISE_VARARGS            1

  27   L4:     LOAD_FAST                3 (page)
               LOAD_ATTR               17 (extend + NULL|self)
               LOAD_FAST                4 (chunk)
               CALL                     1
               POP_TOP
               JUMP_BACKWARD          135 (to L1)

  28   L5:     LOAD_FAST_BORROW         3 (page)
               RETURN_VALUE

  --   L6:     PUSH_EXC_INFO

  23           LOAD_GLOBAL             12 (InterruptedError)
               CHECK_EXC_MATCH
               POP_JUMP_IF_FALSE        5 (to L8)
               NOT_TAKEN
               POP_TOP

  24   L7:     POP_EXCEPT
               JUMP_BACKWARD          151 (to L1)

  23   L8:     RERAISE                  0

  --   L9:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L2 to L3 -> L6 [0]
  L6 to L7 -> L9 [1] lasti
  L8 to L9 -> L9 [1] lasti

Disassembly of <code object __annotate__ at 0x7db29d7cbdf0, file "pydb_vm/io_layer/pager.py", line 31>:
 31           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('page_id')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               3 ('page')
              LOAD_GLOBAL              2 (bytes)
              LOAD_GLOBAL              4 (bytearray)
              BINARY_OP                7 (|)
              LOAD_CONST               4 ('return')
              LOAD_CONST               5 (None)
              BUILD_MAP                4
              RETURN_VALUE

Disassembly of <code object write_page at 0x4c51ff0, file "pydb_vm/io_layer/pager.py", line 31>:
  31            RESUME                   0

  33            LOAD_GLOBAL              1 (page_offset + NULL)
                LOAD_FAST_BORROW         1 (page_id)
                CALL                     1
                STORE_FAST               3 (start)

  34            LOAD_GLOBAL              3 (len + NULL)
                LOAD_FAST_BORROW         2 (page)
                CALL                     1
                LOAD_GLOBAL              4 (PAGE_SIZE)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       32 (to L1)
                NOT_TAKEN

  35            LOAD_GLOBAL              7 (ValueError + NULL)
                LOAD_CONST               1 ('expected a ')
                LOAD_GLOBAL              4 (PAGE_SIZE)
                FORMAT_SIMPLE
                LOAD_CONST               2 ('-byte page, got ')
                LOAD_GLOBAL              3 (len + NULL)
                LOAD_FAST_BORROW         2 (page)
                CALL                     1
                FORMAT_SIMPLE
                LOAD_CONST               3 (' bytes')
                BUILD_STRING             5
                CALL                     1
                RAISE_VARARGS            1

  36    L1:     LOAD_GLOBAL              9 (memoryview + NULL)
                LOAD_FAST_BORROW         2 (page)
                CALL                     1
                STORE_FAST               4 (view)

  37            LOAD_SMALL_INT           0
                STORE_FAST               5 (written)

  38    L2:     LOAD_FAST_BORROW         5 (written)
                LOAD_GLOBAL              4 (PAGE_SIZE)
                COMPARE_OP              18 (bool(<))
                POP_JUMP_IF_FALSE       63 (to L6)
                NOT_TAKEN

  39            NOP

  40    L3:     LOAD_GLOBAL             10 (os)
                LOAD_ATTR               12 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 4 (fd, view)
                LOAD_FAST_BORROW         5 (written)
                LOAD_CONST               4 (None)
                BINARY_SLICE
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 53 (start, written)
                BINARY_OP                0 (+)
                CALL                     3
                STORE_FAST               6 (count)

  43    L4:     LOAD_FAST                6 (count)
                TO_BOOL
                POP_JUMP_IF_TRUE        12 (to L5)
                NOT_TAKEN

  44            LOAD_GLOBAL             17 (OSError + NULL)
                LOAD_CONST               5 ('page write made no progress')
                CALL                     1
                RAISE_VARARGS            1

  45    L5:     LOAD_FAST_LOAD_FAST     86 (written, count)
                BINARY_OP               13 (+=)
                STORE_FAST               5 (written)
                JUMP_BACKWARD           73 (to L2)

  38    L6:     LOAD_CONST               4 (None)
                RETURN_VALUE

  --    L7:     PUSH_EXC_INFO

  41            LOAD_GLOBAL             14 (InterruptedError)
                CHECK_EXC_MATCH
                POP_JUMP_IF_FALSE        5 (to L9)
                NOT_TAKEN
                POP_TOP

  42    L8:     POP_EXCEPT
                JUMP_BACKWARD           89 (to L2)

  41    L9:     RERAISE                  0

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L3 to L4 -> L7 [0]
  L7 to L8 -> L10 [1] lasti
  L9 to L10 -> L10 [1] lasti

Disassembly of <code object open_page_file at 0x4ca0d00, file "pydb_vm/io_layer/pager.py", line 48>:
  48            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  51            LOAD_FAST_BORROW         1 (writable)
                TO_BOOL
                POP_JUMP_IF_FALSE       38 (to L2)
                NOT_TAKEN
                LOAD_GLOBAL              0 (os)
                LOAD_ATTR                2 (O_RDWR)
                LOAD_GLOBAL              0 (os)
                LOAD_ATTR                4 (O_CREAT)
                BINARY_OP                7 (|)
                JUMP_FORWARD            15 (to L3)
        L2:     LOAD_GLOBAL              0 (os)
                LOAD_ATTR                6 (O_RDONLY)
        L3:     STORE_FAST               2 (flags)

  52            LOAD_GLOBAL              0 (os)
                LOAD_ATTR                8 (open)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 2 (path, flags)
                LOAD_CONST               1 (384)
                CALL                     3
                STORE_FAST               3 (fd)

  53    L4:     NOP

  54    L5:     LOAD_FAST_BORROW         1 (writable)
                TO_BOOL
                POP_JUMP_IF_FALSE       38 (to L6)
                NOT_TAKEN

  55            LOAD_GLOBAL             10 (fcntl)
                LOAD_ATTR               12 (flock)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (fd)
                LOAD_GLOBAL             10 (fcntl)
                LOAD_ATTR               14 (LOCK_EX)
                CALL                     2
                POP_TOP

  56    L6:     LOAD_FAST_BORROW         3 (fd)
                YIELD_VALUE              0
                RESUME                   1
                POP_TOP

  58    L7:     LOAD_GLOBAL              0 (os)
                LOAD_ATTR               16 (close)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (fd)
                CALL                     1
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --    L8:     PUSH_EXC_INFO

  58            LOAD_GLOBAL              0 (os)
                LOAD_ATTR               16 (close)
                PUSH_NULL
                LOAD_FAST                3 (fd)
                CALL                     1
                POP_TOP
                RERAISE                  0

  --    L9:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L10:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L4 -> L10 [0] lasti
  L5 to L7 -> L8 [0]
  L7 to L8 -> L10 [0] lasti
  L8 to L9 -> L9 [1] lasti
  L9 to L10 -> L10 [0] lasti

Disassembly of <code object __annotate__ at 0x7db29d7ea230, file "pydb_vm/io_layer/pager.py", line 61>:
 61           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('return')
              LOAD_GLOBAL              0 (int)
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object page_count at 0x7db29d78bc90, file "pydb_vm/io_layer/pager.py", line 61>:
 61           RESUME                   0

 63           LOAD_GLOBAL              1 (divmod + NULL)
              LOAD_GLOBAL              2 (os)
              LOAD_ATTR                4 (fstat)
              PUSH_NULL
              LOAD_FAST_BORROW         0 (fd)
              CALL                     1
              LOAD_ATTR                6 (st_size)
              LOAD_GLOBAL              8 (PAGE_SIZE)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   18 (count, trailing)

 64           LOAD_FAST_BORROW         2 (trailing)
              TO_BOOL
              POP_JUMP_IF_FALSE       16 (to L1)
              NOT_TAKEN

 65           LOAD_GLOBAL             11 (ValueError + NULL)
              LOAD_CONST               1 ('database ends with ')
              LOAD_FAST_BORROW         2 (trailing)
              FORMAT_SIMPLE
              LOAD_CONST               2 (' bytes of a partial page')
              BUILD_STRING             3
              CALL                     1
              RAISE_VARARGS            1

 66   L1:     LOAD_FAST_BORROW         1 (count)
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d7eb430, file "pydb_vm/io_layer/pager.py", line 69>:
 69           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('return')
              LOAD_GLOBAL              0 (int)
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object allocate_page at 0x7db29d62c030, file "pydb_vm/io_layer/pager.py", line 69>:
  69           RESUME                   0

  71           LOAD_GLOBAL              1 (page_count + NULL)
               LOAD_FAST_BORROW         0 (fd)
               CALL                     1
               STORE_FAST               1 (page_id)

  72           LOAD_GLOBAL              3 (empty_page + NULL)
               LOAD_FAST_BORROW         1 (page_id)
               CALL                     1
               STORE_FAST               2 (page)

  73           NOP

  74   L1:     LOAD_GLOBAL              5 (write_page + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (fd, page_id)
               LOAD_FAST_BORROW         2 (page)
               CALL                     3
               POP_TOP

  78   L2:     LOAD_FAST_BORROW         1 (page_id)
               RETURN_VALUE

  --   L3:     PUSH_EXC_INFO

  75           LOAD_GLOBAL              6 (OSError)
               CHECK_EXC_MATCH
               POP_JUMP_IF_FALSE       36 (to L4)
               NOT_TAKEN
               POP_TOP

  76           LOAD_GLOBAL              8 (os)
               LOAD_ATTR               10 (ftruncate)
               PUSH_NULL
               LOAD_FAST_LOAD_FAST      1 (fd, page_id)
               LOAD_GLOBAL             12 (PAGE_SIZE)
               BINARY_OP                5 (*)
               CALL                     2
               POP_TOP

  77           RAISE_VARARGS            0

  75   L4:     RERAISE                  0

  --   L5:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [0]
  L3 to L5 -> L5 [1] lasti

```

### pydb_vm/io_layer/snapshot.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Read a fixed committed WAL prefix over checkpointed database pages.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('contextmanager',))
              IMPORT_NAME              1 (contextlib)
              IMPORT_FROM              2 (contextmanager)
              STORE_NAME               2 (contextmanager)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              3 (os)
              STORE_NAME               3 (os)

  5           LOAD_SMALL_INT           2
              LOAD_CONST               3 (('BufferPool',))
              IMPORT_NAME              4 (buffer.pool)
              IMPORT_FROM              5 (BufferPool)
              STORE_NAME               5 (BufferPool)
              POP_TOP

  6           LOAD_SMALL_INT           1
              LOAD_CONST               4 (('PAGE_SIZE', 'empty_page'))
              IMPORT_NAME              6 (page)
              IMPORT_FROM              7 (PAGE_SIZE)
              STORE_NAME               7 (PAGE_SIZE)
              IMPORT_FROM              8 (empty_page)
              STORE_NAME               8 (empty_page)
              POP_TOP

  7           LOAD_SMALL_INT           1
              LOAD_CONST               5 (('page_count', 'read_page'))
              IMPORT_NAME              9 (pager)
              IMPORT_FROM             10 (page_count)
              STORE_NAME              10 (page_count)
              IMPORT_FROM             11 (read_page)
              STORE_NAME              11 (read_page)
              POP_TOP

  8           LOAD_SMALL_INT           1
              LOAD_CONST               6 (('CHECKSUM', 'PREFIX', '_pread', '_pwrite_all', 'committed_transactions'))
              IMPORT_NAME             12 (wal)
              IMPORT_FROM             13 (CHECKSUM)
              STORE_NAME              13 (CHECKSUM)
              IMPORT_FROM             14 (PREFIX)
              STORE_NAME              14 (PREFIX)
              IMPORT_FROM             15 (_pread)
              STORE_NAME              15 (_pread)
              IMPORT_FROM             16 (_pwrite_all)
              STORE_NAME              16 (_pwrite_all)
              IMPORT_FROM             17 (committed_transactions)
              STORE_NAME              17 (committed_transactions)
              POP_TOP

 11           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object Snapshot at 0x7db29d736bc0, file "pydb_vm/io_layer/snapshot.py", line 11>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('Snapshot')
              CALL                     2
              STORE_NAME              18 (Snapshot)

 41           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               9 (<code object Transaction at 0x7db29d6457f0, file "pydb_vm/io_layer/snapshot.py", line 41>)
              MAKE_FUNCTION
              LOAD_CONST              10 ('Transaction')
              CALL                     2
              STORE_NAME              19 (Transaction)
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object Snapshot at 0x7db29d736bc0, file "pydb_vm/io_layer/snapshot.py", line 11>:
  --           MAKE_CELL                0 (__classdict__)

  11           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('Snapshot')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          11
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  12           LOAD_CONST               6 ((None,))
               LOAD_CONST               2 (<code object __init__ at 0x4c38890, file "pydb_vm/io_layer/snapshot.py", line 12>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   1 (defaults)
               STORE_NAME               4 (__init__)

  26           LOAD_CONST               3 (<code object read at 0x7db29d7a1430, file "pydb_vm/io_layer/snapshot.py", line 26>)
               MAKE_FUNCTION
               STORE_NAME               5 (read)

  33           LOAD_CONST               4 (<code object _load at 0x7db29dfb7a50, file "pydb_vm/io_layer/snapshot.py", line 33>)
               MAKE_FUNCTION
               STORE_NAME               6 (_load)
               LOAD_CONST               5 (('_base_id', '_db', '_index', '_wal', 'lsn', 'page_count', 'pool'))
               STORE_NAME               7 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               8 (__classdictcell__)
               LOAD_CONST               1 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x4c38890, file "pydb_vm/io_layer/snapshot.py", line 12>:
 12           RESUME                   0

 13           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (db, wal)
              LOAD_FAST_BORROW         3 (index)
              SWAP                     3
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               0 (_db)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (_wal)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               2 (_index)

 14           LOAD_FAST_BORROW         5 (pool)
              POP_JUMP_IF_NONE         3 (to L1)
              NOT_TAKEN
              LOAD_FAST                5 (pool)
              JUMP_FORWARD            10 (to L2)
      L1:     LOAD_GLOBAL              7 (BufferPool + NULL)
              LOAD_CONST               0 (None)
              CALL                     1
      L2:     LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               4 (pool)

 15           LOAD_GLOBAL             10 (os)
              LOAD_ATTR               12 (fstat)
              PUSH_NULL
              LOAD_FAST_BORROW         1 (db)
              CALL                     1
              STORE_FAST               6 (stat)

 16           LOAD_FAST_BORROW         6 (stat)
              LOAD_ATTR               14 (st_dev)
              LOAD_FAST_BORROW         6 (stat)
              LOAD_ATTR               16 (st_ino)
              LOAD_FAST_BORROW         6 (stat)
              LOAD_ATTR               18 (st_mtime_ns)
              LOAD_FAST_BORROW         6 (stat)
              LOAD_ATTR               20 (st_ctime_ns)
              BUILD_TUPLE              4
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              11 (_base_id)

 17           LOAD_GLOBAL             25 (page_count + NULL)
              LOAD_FAST_BORROW         1 (db)
              CALL                     1
              LOAD_SMALL_INT           0
              SWAP                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              12 (page_count)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              13 (lsn)

 18           LOAD_GLOBAL             29 (committed_transactions + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (wal, limit)
              CALL                     2
              GET_ITER
      L3:     FOR_ITER               237 (to L6)
              UNPACK_SEQUENCE          3
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              13 (lsn)
              STORE_FAST_STORE_FAST  120 (pos, end)

 19   L4:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 120 (pos, end)
              LOAD_GLOBAL             30 (PREFIX)
              LOAD_ATTR               32 (size)
              BINARY_OP               10 (-)
              LOAD_GLOBAL             34 (CHECKSUM)
              LOAD_ATTR               32 (size)
              BINARY_OP               10 (-)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE         3 (to L5)
              NOT_TAKEN
              JUMP_BACKWARD           61 (to L3)

 20   L5:     LOAD_GLOBAL             30 (PREFIX)
              LOAD_ATTR               36 (unpack)
              PUSH_NULL
              LOAD_GLOBAL             39 (_pread + NULL)
              LOAD_FAST_BORROW         2 (wal)
              LOAD_GLOBAL             30 (PREFIX)
              LOAD_ATTR               32 (size)
              LOAD_FAST_BORROW         7 (pos)
              CALL                     3
              CALL                     1
              UNPACK_SEQUENCE          3
              POP_TOP
              STORE_FAST_STORE_FAST  154 (_, page_id)

 21           LOAD_FAST_BORROW         7 (pos)
              LOAD_GLOBAL             30 (PREFIX)
              LOAD_ATTR               32 (size)
              BINARY_OP                0 (+)
              STORE_FAST              11 (data_offset)

 22           LOAD_GLOBAL             41 (_pwrite_all + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 59 (index, data_offset)
              LOAD_ATTR               43 (to_bytes + NULL|self)
              LOAD_SMALL_INT           8
              LOAD_CONST               1 ('little')
              CALL                     2
              LOAD_FAST_BORROW        10 (page_id)
              LOAD_SMALL_INT           8
              BINARY_OP                5 (*)
              CALL                     3
              POP_TOP

 23           LOAD_GLOBAL             45 (max + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               24 (page_count)
              LOAD_FAST_BORROW        10 (page_id)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)
              CALL                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              12 (page_count)

 24           LOAD_FAST_BORROW        11 (data_offset)
              LOAD_GLOBAL             46 (PAGE_SIZE)
              BINARY_OP                0 (+)
              LOAD_GLOBAL             34 (CHECKSUM)
              LOAD_ATTR               32 (size)
              BINARY_OP                0 (+)
              STORE_FAST               7 (pos)
              JUMP_BACKWARD          228 (to L4)

 18   L6:     END_FOR
              POP_ITER
              LOAD_CONST               0 (None)
              RETURN_VALUE

Disassembly of <code object read at 0x7db29d7a1430, file "pydb_vm/io_layer/snapshot.py", line 26>:
  26           RESUME                   0

  27           LOAD_SMALL_INT           0
               LOAD_FAST                1 (page_id)
               SWAP                     2
               COPY                     2
               COMPARE_OP              58 (bool(<=))
               POP_JUMP_IF_FALSE       18 (to L1)
               NOT_TAKEN
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (page_count)
               COMPARE_OP              18 (bool(<))
               POP_JUMP_IF_TRUE        14 (to L3)
               NOT_TAKEN
               JUMP_FORWARD             1 (to L2)
       L1:     POP_TOP

  28   L2:     LOAD_GLOBAL              3 (IndexError + NULL)
               LOAD_CONST               1 ('page outside snapshot')
               CALL                     1
               RAISE_VARARGS            1

  29   L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                4 (_base_id)
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                6 (lsn)
               LOAD_FAST_BORROW         1 (page_id)
               BUILD_TUPLE              3
               STORE_FAST               2 (key)

  30           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                8 (pool)
               LOAD_ATTR               11 (pin + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 32 (key, self)
               LOAD_ATTR               12 (_load)
               LOAD_CONST               2 (('load',))
               CALL_KW                  2
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L4:     STORE_FAST               3 (frame)

  31           LOAD_GLOBAL             15 (bytearray + NULL)
               LOAD_FAST_BORROW         3 (frame)
               CALL                     1

  30   L5:     SWAP                     3
               SWAP                     2
               LOAD_CONST               3 (None)
               LOAD_CONST               3 (None)
               LOAD_CONST               3 (None)
               CALL                     3
               POP_TOP
               RETURN_VALUE
       L6:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L7)
               NOT_TAKEN
               RERAISE                  2
       L7:     POP_TOP
       L8:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST               3 (None)
               RETURN_VALUE

  --   L9:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L4 to L5 -> L6 [2] lasti
  L6 to L8 -> L9 [4] lasti

Disassembly of <code object _load at 0x7db29dfb7a50, file "pydb_vm/io_layer/snapshot.py", line 33>:
 33           RESUME                   0

 34           LOAD_FAST_BORROW         1 (key)
              LOAD_CONST               2 (-1)
              BINARY_OP               26 ([])
              STORE_FAST               2 (page_id)

 35           LOAD_GLOBAL              0 (int)
              LOAD_ATTR                3 (from_bytes + NULL|self)
              LOAD_GLOBAL              4 (os)
              LOAD_ATTR                6 (pread)
              PUSH_NULL
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (_index)
              LOAD_SMALL_INT           8
              LOAD_FAST_BORROW         2 (page_id)
              LOAD_SMALL_INT           8
              BINARY_OP                5 (*)
              CALL                     3
              LOAD_CONST               1 ('little')
              CALL                     2
              STORE_FAST               3 (pos)

 36           LOAD_FAST_BORROW         3 (pos)
              TO_BOOL
              POP_JUMP_IF_FALSE       37 (to L1)
              NOT_TAKEN

 37           LOAD_GLOBAL             11 (bytearray + NULL)
              LOAD_GLOBAL             13 (_pread + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (_wal)
              LOAD_GLOBAL             16 (PAGE_SIZE)
              LOAD_FAST_BORROW         3 (pos)
              CALL                     3
              CALL                     1
              RETURN_VALUE

 38   L1:     LOAD_GLOBAL             19 (read_page + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               20 (_db)
              LOAD_FAST_BORROW         2 (page_id)
              CALL                     2
              RETURN_VALUE

Disassembly of <code object Transaction at 0x7db29d6457f0, file "pydb_vm/io_layer/snapshot.py", line 41>:
  --           MAKE_CELL                0 (__classdict__)

  41           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('Transaction')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          41
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  42           LOAD_CONST               1 ('Stage distinct after-images in a temporary file before WAL publication.')
               STORE_NAME               4 (__doc__)

  43           LOAD_CONST               2 (<code object __init__ at 0x7db29d61cb90, file "pydb_vm/io_layer/snapshot.py", line 43>)
               MAKE_FUNCTION
               STORE_NAME               5 (__init__)

  49           LOAD_CONST               3 (<code object _position at 0x7db29d660810, file "pydb_vm/io_layer/snapshot.py", line 49>)
               MAKE_FUNCTION
               STORE_NAME               6 (_position)

  52           LOAD_CONST               4 (<code object read at 0x7db29dffe1f0, file "pydb_vm/io_layer/snapshot.py", line 52>)
               MAKE_FUNCTION
               STORE_NAME               7 (read)

  60           LOAD_CONST               5 (<code object write at 0x4c2d1a0, file "pydb_vm/io_layer/snapshot.py", line 60>)
               MAKE_FUNCTION
               STORE_NAME               8 (write)

  75           LOAD_CONST               6 (<code object allocate at 0x7db29dfe77e0, file "pydb_vm/io_layer/snapshot.py", line 75>)
               MAKE_FUNCTION
               STORE_NAME               9 (allocate)

  86           LOAD_CONST               7 (<code object images at 0x7db29dffe5b0, file "pydb_vm/io_layer/snapshot.py", line 86>)
               MAKE_FUNCTION
               STORE_NAME              10 (images)

  93           LOAD_NAME               11 (contextmanager)

  94           LOAD_CONST               8 (<code object mutation at 0x7db29d6221f0, file "pydb_vm/io_layer/snapshot.py", line 93>)
               MAKE_FUNCTION

  93           CALL                     0

  94           STORE_NAME              12 (mutation)
               LOAD_CONST               9 (('_base', '_index', '_stage', 'end', 'failed', 'lsn', 'page_count', 'txid'))
               STORE_NAME              13 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              14 (__classdictcell__)
               LOAD_CONST              10 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x7db29d61cb90, file "pydb_vm/io_layer/snapshot.py", line 43>:
 43           RESUME                   0

 44           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (base, stage_fd)
              LOAD_FAST_BORROW         3 (index_fd)
              SWAP                     3
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               0 (_base)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (_stage)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               2 (_index)

 45           LOAD_FAST_BORROW         1 (base)
              LOAD_ATTR                6 (page_count)
              LOAD_FAST_BORROW         1 (base)
              LOAD_ATTR                8 (lsn)
              SWAP                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               3 (page_count)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               4 (lsn)

 46           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (lsn)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               5 (txid)

 47           LOAD_SMALL_INT           0
              LOAD_CONST               1 (False)
              SWAP                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               6 (end)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               7 (failed)
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object _position at 0x7db29d660810, file "pydb_vm/io_layer/snapshot.py", line 49>:
 49           RESUME                   0

 50           LOAD_GLOBAL              0 (int)
              LOAD_ATTR                3 (from_bytes + NULL|self)
              LOAD_GLOBAL              4 (os)
              LOAD_ATTR                6 (pread)
              PUSH_NULL
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (_index)
              LOAD_SMALL_INT           8
              LOAD_FAST_BORROW         1 (page_id)
              LOAD_SMALL_INT           8
              BINARY_OP                5 (*)
              CALL                     3
              LOAD_CONST               1 ('little')
              CALL                     2
              RETURN_VALUE

Disassembly of <code object read at 0x7db29dffe1f0, file "pydb_vm/io_layer/snapshot.py", line 52>:
 52           RESUME                   0

 53           LOAD_SMALL_INT           0
              LOAD_FAST                1 (page_id)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE       18 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (page_count)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L3)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L2)
      L1:     POP_TOP

 54   L2:     LOAD_GLOBAL              3 (IndexError + NULL)
              LOAD_CONST               1 ('page outside transaction')
              CALL                     1
              RAISE_VARARGS            1

 55   L3:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (_position + NULL|self)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              STORE_FAST               2 (value)

 56           LOAD_FAST_BORROW         2 (value)
              TO_BOOL
              POP_JUMP_IF_FALSE       44 (to L4)
              NOT_TAKEN

 57           LOAD_GLOBAL              7 (bytearray + NULL)
              LOAD_GLOBAL              9 (_pread + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               10 (_stage)
              LOAD_GLOBAL             12 (PAGE_SIZE)
              LOAD_FAST_BORROW         2 (value)
              LOAD_SMALL_INT           1
              BINARY_OP               10 (-)
              CALL                     3
              CALL                     1
              RETURN_VALUE

 58   L4:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (_base)
              LOAD_ATTR               17 (read + NULL|self)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object write at 0x4c2d1a0, file "pydb_vm/io_layer/snapshot.py", line 60>:
  60            RESUME                   0

  61            LOAD_SMALL_INT           0
                LOAD_FAST                1 (page_id)
                SWAP                     2
                COPY                     2
                COMPARE_OP              58 (bool(<=))
                POP_JUMP_IF_FALSE       18 (to L1)
                NOT_TAKEN
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (page_count)
                COMPARE_OP              18 (bool(<))
                POP_JUMP_IF_FALSE       24 (to L3)
                NOT_TAKEN
                JUMP_FORWARD             2 (to L2)
        L1:     POP_TOP
                JUMP_FORWARD            20 (to L3)
        L2:     LOAD_GLOBAL              3 (len + NULL)
                LOAD_FAST_BORROW         2 (page)
                CALL                     1
                LOAD_GLOBAL              4 (PAGE_SIZE)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L4)
                NOT_TAKEN

  62    L3:     LOAD_GLOBAL              7 (ValueError + NULL)
                LOAD_CONST               1 ('invalid transaction page')
                CALL                     1
                RAISE_VARARGS            1

  63    L4:     LOAD_GLOBAL              8 (int)
                LOAD_ATTR               11 (from_bytes + NULL|self)
                LOAD_FAST_BORROW         2 (page)
                LOAD_CONST               2 (slice(None, 4, None))
                BINARY_OP               26 ([])
                LOAD_CONST               3 ('little')
                CALL                     2
                LOAD_FAST_BORROW         1 (page_id)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L5)
                NOT_TAKEN

  64            LOAD_GLOBAL              7 (ValueError + NULL)
                LOAD_CONST               4 ('transaction page ID mismatch')
                CALL                     1
                RAISE_VARARGS            1

  65    L5:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               13 (_position + NULL|self)
                LOAD_FAST_BORROW         1 (page_id)
                CALL                     1
                STORE_FAST               3 (pos)

  66            NOP

  67    L6:     LOAD_GLOBAL             15 (_pwrite_all + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               16 (_stage)
                LOAD_FAST_LOAD_FAST     35 (page, pos)
                TO_BOOL
                POP_JUMP_IF_FALSE       10 (to L7)
                NOT_TAKEN
                LOAD_FAST_BORROW         3 (pos)
                LOAD_SMALL_INT           1
                BINARY_OP               10 (-)
                JUMP_FORWARD            11 (to L8)
        L7:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               18 (end)
        L8:     CALL                     3
                POP_TOP

  68            LOAD_FAST_BORROW         3 (pos)
                TO_BOOL
                POP_JUMP_IF_TRUE        95 (to L12)
        L9:     NOT_TAKEN

  69   L10:     LOAD_GLOBAL             15 (_pwrite_all + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               20 (_index)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               18 (end)
                LOAD_SMALL_INT           1
                BINARY_OP                0 (+)
                LOAD_ATTR               23 (to_bytes + NULL|self)
                LOAD_SMALL_INT           8
                LOAD_CONST               3 ('little')
                CALL                     2
                LOAD_FAST_BORROW         1 (page_id)
                LOAD_SMALL_INT           8
                BINARY_OP                5 (*)
                CALL                     3
                POP_TOP

  70            LOAD_FAST_BORROW         0 (self)
                COPY                     1
                LOAD_ATTR               18 (end)
                LOAD_GLOBAL              4 (PAGE_SIZE)
                BINARY_OP               13 (+=)
                SWAP                     2
                STORE_ATTR               9 (end)
       L11:     LOAD_CONST               6 (None)
                RETURN_VALUE

  68   L12:     LOAD_CONST               6 (None)
                RETURN_VALUE

  --   L13:     PUSH_EXC_INFO

  71            LOAD_GLOBAL             24 (OSError)
                CHECK_EXC_MATCH
                POP_JUMP_IF_FALSE       10 (to L14)
                NOT_TAKEN
                POP_TOP

  72            LOAD_CONST               5 (True)
                LOAD_FAST                0 (self)
                STORE_ATTR              13 (failed)

  73            RAISE_VARARGS            0

  71   L14:     RERAISE                  0

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L6 to L9 -> L13 [0]
  L10 to L11 -> L13 [0]
  L13 to L15 -> L15 [1] lasti

Disassembly of <code object allocate at 0x7db29dfe77e0, file "pydb_vm/io_layer/snapshot.py", line 75>:
  75           RESUME                   0

  76           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (page_count)
               STORE_FAST               1 (page_id)

  77           LOAD_GLOBAL              3 (empty_page + NULL)
               LOAD_FAST_BORROW         1 (page_id)
               CALL                     1
               STORE_FAST               2 (fresh)

  78           LOAD_FAST_BORROW         0 (self)
               COPY                     1
               LOAD_ATTR                0 (page_count)
               LOAD_SMALL_INT           1
               BINARY_OP               13 (+=)
               SWAP                     2
               STORE_ATTR               0 (page_count)

  79           NOP

  80   L1:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                5 (write + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page_id, fresh)
               CALL                     2
               POP_TOP

  84   L2:     LOAD_FAST_BORROW         1 (page_id)
               RETURN_VALUE

  --   L3:     PUSH_EXC_INFO

  81           LOAD_GLOBAL              6 (Exception)
               CHECK_EXC_MATCH
               POP_JUMP_IF_FALSE       28 (to L4)
               NOT_TAKEN
               POP_TOP

  82           LOAD_FAST                0 (self)
               COPY                     1
               LOAD_ATTR                0 (page_count)
               LOAD_SMALL_INT           1
               BINARY_OP               23 (-=)
               SWAP                     2
               STORE_ATTR               0 (page_count)

  83           RAISE_VARARGS            0

  81   L4:     RERAISE                  0

  --   L5:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [0]
  L3 to L5 -> L5 [1] lasti

Disassembly of <code object images at 0x7db29dffe5b0, file "pydb_vm/io_layer/snapshot.py", line 86>:
  86           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  87           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (failed)
               TO_BOOL
               POP_JUMP_IF_FALSE       12 (to L2)
               NOT_TAKEN

  88           LOAD_GLOBAL              3 (RuntimeError + NULL)
               LOAD_CONST               0 ('transaction staging failed')
               CALL                     1
               RAISE_VARARGS            1

  89   L2:     LOAD_GLOBAL              5 (range + NULL)
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                6 (end)
               LOAD_GLOBAL              8 (PAGE_SIZE)
               CALL                     3
               GET_ITER
       L3:     FOR_ITER                63 (to L4)
               STORE_FAST               1 (pos)

  90           LOAD_GLOBAL             11 (_pread + NULL)
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               12 (_stage)
               LOAD_GLOBAL              8 (PAGE_SIZE)
               LOAD_FAST_BORROW         1 (pos)
               CALL                     3
               STORE_FAST               2 (page)

  91           LOAD_GLOBAL             14 (int)
               LOAD_ATTR               17 (from_bytes + NULL|self)
               LOAD_FAST_BORROW         2 (page)
               LOAD_CONST               1 (slice(None, 4, None))
               BINARY_OP               26 ([])
               LOAD_CONST               2 ('little')
               CALL                     2
               LOAD_FAST_BORROW         2 (page)
               BUILD_TUPLE              2
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           65 (to L3)

  89   L4:     END_FOR
               POP_ITER
               LOAD_CONST               3 (None)
               RETURN_VALUE

  --   L5:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L5 -> L5 [0] lasti

Disassembly of <code object mutation at 0x7db29d6221f0, file "pydb_vm/io_layer/snapshot.py", line 93>:
  93           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  95   L2:     NOP

  96   L3:     LOAD_CONST               0 (None)
               YIELD_VALUE              0
               RESUME                   1
               POP_TOP
       L4:     LOAD_CONST               0 (None)
               RETURN_VALUE

  --   L5:     PUSH_EXC_INFO

  97           LOAD_GLOBAL              0 (BaseException)
               CHECK_EXC_MATCH
               POP_JUMP_IF_FALSE       10 (to L6)
               NOT_TAKEN
               POP_TOP

  98           LOAD_CONST               1 (True)
               LOAD_FAST                0 (self)
               STORE_ATTR               1 (failed)

  99           RAISE_VARARGS            0

  97   L6:     RERAISE                  0

  --   L7:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
       L8:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L8 [0] lasti
  L3 to L4 -> L5 [0]
  L4 to L5 -> L8 [0] lasti
  L5 to L7 -> L7 [1] lasti
  L7 to L8 -> L8 [0] lasti

```

### pydb_vm/io_layer/table.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('A table heap with a persistent directory of data pages and free byte counts.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Struct',))
              IMPORT_NAME              1 (struct)
              IMPORT_FROM              2 (Struct)
              STORE_NAME               2 (Struct)
              POP_TOP

  4           LOAD_SMALL_INT           1
              LOAD_CONST               2 (('DEAD', 'INLINE', 'POINTER', 'REFERENCE', 'VERSION', 'entry', 'put', 'row_at', 'tombstone'))
              IMPORT_NAME              3 (heap_row)
              IMPORT_FROM              4 (DEAD)
              STORE_NAME               4 (DEAD)
              IMPORT_FROM              5 (INLINE)
              STORE_NAME               5 (INLINE)
              IMPORT_FROM              6 (POINTER)
              STORE_NAME               6 (POINTER)
              IMPORT_FROM              7 (REFERENCE)
              STORE_NAME               7 (REFERENCE)
              IMPORT_FROM              8 (VERSION)
              STORE_NAME               8 (VERSION)
              IMPORT_FROM              9 (entry)
              STORE_NAME               9 (entry)
              IMPORT_FROM             10 (put)
              STORE_NAME              10 (put)
              IMPORT_FROM             11 (row_at)
              STORE_NAME              11 (row_at)
              IMPORT_FROM             12 (tombstone)
              STORE_NAME              12 (tombstone)
              POP_TOP

  5           LOAD_SMALL_INT           1
              LOAD_CONST               3 (('CAPACITY', 'END', 'chain_pages', 'overflow_page'))
              IMPORT_NAME             13 (overflow)
              IMPORT_FROM             14 (CAPACITY)
              STORE_NAME              14 (CAPACITY)
              IMPORT_FROM             15 (END)
              STORE_NAME              15 (END)
              IMPORT_FROM             16 (chain_pages)
              STORE_NAME              16 (chain_pages)
              IMPORT_FROM             17 (overflow_page)
              STORE_NAME              17 (overflow_page)
              POP_TOP

  6           LOAD_SMALL_INT           1
              LOAD_CONST               4 (('PAGE_HEADER', 'PAGE_SIZE', 'SLOT', 'read_page_header'))
              IMPORT_NAME             18 (page)
              IMPORT_FROM             19 (PAGE_HEADER)
              STORE_NAME              19 (PAGE_HEADER)
              IMPORT_FROM             20 (PAGE_SIZE)
              STORE_NAME              20 (PAGE_SIZE)
              IMPORT_FROM             21 (SLOT)
              STORE_NAME              21 (SLOT)
              IMPORT_FROM             22 (read_page_header)
              STORE_NAME              22 (read_page_header)
              POP_TOP

  8           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               5 ('<IQ4sQQH')
              CALL                     1
              STORE_NAME              23 (DIRECTORY)

  9           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               6 ('<IH')
              CALL                     1
              STORE_NAME              24 (SPACE)

 10           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               7 ('<IQ4sQ')
              CALL                     1
              STORE_NAME              25 (FREE_PAGE)

 11           LOAD_NAME                2 (Struct)
              PUSH_NULL
              LOAD_CONST               8 ('<Q')
              CALL                     1
              STORE_NAME              26 (LINK)

 12           LOAD_SMALL_INT          24
              STORE_NAME              27 (FREE_HEAD)

 13           LOAD_NAME               20 (PAGE_SIZE)
              LOAD_NAME               23 (DIRECTORY)
              LOAD_ATTR               56 (size)
              BINARY_OP               10 (-)
              LOAD_NAME               24 (SPACE)
              LOAD_ATTR               56 (size)
              BINARY_OP                2 (//)
              STORE_NAME              29 (LIMIT)

 14           LOAD_CONST               9 (b'HRT1')
              LOAD_CONST              10 (b'HDI1')
              SWAP                     2
              STORE_NAME              30 (ROOT)
              STORE_NAME              31 (BRANCH)

 17           LOAD_CONST              11 (<code object directory_page at 0x7db29d7fe830, file "pydb_vm/io_layer/table.py", line 17>)
              MAKE_FUNCTION
              STORE_NAME              32 (directory_page)

 23           LOAD_CONST              12 (<code object directory_fields at 0x7db29dfb7a50, file "pydb_vm/io_layer/table.py", line 23>)
              MAKE_FUNCTION
              STORE_NAME              33 (directory_fields)

 34           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              13 (<code object Heap at 0x7db29d661290, file "pydb_vm/io_layer/table.py", line 34>)
              MAKE_FUNCTION
              LOAD_CONST              14 ('Heap')
              CALL                     2
              STORE_NAME              34 (Heap)
              LOAD_CONST              15 (None)
              RETURN_VALUE

Disassembly of <code object directory_page at 0x7db29d7fe830, file "pydb_vm/io_layer/table.py", line 17>:
 17           RESUME                   0

 18           LOAD_GLOBAL              1 (bytearray + NULL)
              LOAD_GLOBAL              2 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               2 (page)

 19           LOAD_GLOBAL              4 (DIRECTORY)
              LOAD_ATTR                7 (pack_into + NULL|self)
              LOAD_FAST_BORROW         2 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         0 (number)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         1 (tag)
              LOAD_GLOBAL              8 (END)
              LOAD_GLOBAL              8 (END)
              LOAD_SMALL_INT           0
              CALL                     8
              POP_TOP

 20           LOAD_FAST_BORROW         2 (page)
              RETURN_VALUE

Disassembly of <code object directory_fields at 0x7db29dfb7a50, file "pydb_vm/io_layer/table.py", line 23>:
 23           RESUME                   0

 24           LOAD_GLOBAL              0 (DIRECTORY)
              LOAD_ATTR                3 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (page)
              CALL                     1
              UNPACK_SEQUENCE          6
              STORE_FAST_STORE_FAST   69 (identity, _)
              STORE_FAST_STORE_FAST  103 (stored, link)
              STORE_FAST_STORE_FAST  137 (free, count)

 25           LOAD_FAST_BORROW_LOAD_FAST_BORROW 65 (identity, number)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        18 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 38 (tag, stored)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        12 (to L1)
              NOT_TAKEN
              LOAD_FAST_BORROW         9 (count)
              LOAD_GLOBAL              4 (LIMIT)
              COMPARE_OP             148 (bool(>))
              POP_JUMP_IF_FALSE       12 (to L2)
              NOT_TAKEN

 26   L1:     LOAD_GLOBAL              7 (ValueError + NULL)
              LOAD_CONST               0 ('invalid heap directory')
              CALL                     1
              RAISE_VARARGS            1

 27   L2:     LOAD_FAST_BORROW         7 (link)
              LOAD_GLOBAL              8 (END)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       28 (to L5)
              NOT_TAKEN
              LOAD_FAST_LOAD_FAST     23 (number, link)
              SWAP                     2
              COPY                     2
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE        8 (to L3)
              NOT_TAKEN
              LOAD_FAST_BORROW         3 (page_count)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L5)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L4)
      L3:     POP_TOP

 28   L4:     LOAD_GLOBAL              7 (ValueError + NULL)
              LOAD_CONST               1 ('invalid heap directory link')
              CALL                     1
              RAISE_VARARGS            1

 29   L5:     LOAD_FAST_BORROW         8 (free)
              LOAD_GLOBAL              8 (END)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       29 (to L8)
              NOT_TAKEN
              LOAD_SMALL_INT           0
              LOAD_FAST                8 (free)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE        8 (to L6)
              NOT_TAKEN
              LOAD_FAST_BORROW         3 (page_count)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L8)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L7)
      L6:     POP_TOP

 30   L7:     LOAD_GLOBAL              7 (ValueError + NULL)
              LOAD_CONST               2 ('invalid heap free list')
              CALL                     1
              RAISE_VARARGS            1

 31   L8:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 120 (link, free)
              LOAD_FAST_BORROW         9 (count)
              BUILD_TUPLE              3
              RETURN_VALUE

Disassembly of <code object Heap at 0x7db29d661290, file "pydb_vm/io_layer/table.py", line 34>:
  --           MAKE_CELL                0 (__classdict__)

  34           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('Heap')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          34
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  35           LOAD_CONST               1 (<code object __init__ at 0x7db29e04ed30, file "pydb_vm/io_layer/table.py", line 35>)
               MAKE_FUNCTION
               STORE_NAME               4 (__init__)

  38           LOAD_NAME                5 (classmethod)

  39           LOAD_CONST               2 (<code object create at 0x7db29d660810, file "pydb_vm/io_layer/table.py", line 38>)
               MAKE_FUNCTION

  38           CALL                     0

  39           STORE_NAME               6 (create)

  44           LOAD_CONST               3 (<code object directories at 0x7db29dffe1f0, file "pydb_vm/io_layer/table.py", line 44>)
               MAKE_FUNCTION
               STORE_NAME               7 (directories)

  53           LOAD_CONST               4 (<code object _space at 0x4c71590, file "pydb_vm/io_layer/table.py", line 53>)
               MAKE_FUNCTION
               STORE_NAME               8 (_space)

  73           LOAD_CONST               5 (<code object _store_entry at 0x4b9cd80, file "pydb_vm/io_layer/table.py", line 73>)
               MAKE_FUNCTION
               STORE_NAME               9 (_store_entry)

  84           LOAD_CONST               6 (<code object append at 0x4d1d050, file "pydb_vm/io_layer/table.py", line 84>)
               MAKE_FUNCTION
               STORE_NAME              10 (append)

  97           LOAD_CONST               7 (<code object _reserve_chunk at 0x4cfa590, file "pydb_vm/io_layer/table.py", line 97>)
               MAKE_FUNCTION
               STORE_NAME              11 (_reserve_chunk)

 110           LOAD_CONST               8 (<code object _release_chunk at 0x4ca0d00, file "pydb_vm/io_layer/table.py", line 110>)
               MAKE_FUNCTION
               STORE_NAME              12 (_release_chunk)

 120           LOAD_CONST               9 (<code object scan at 0x4cc7440, file "pydb_vm/io_layer/table.py", line 120>)
               MAKE_FUNCTION
               STORE_NAME              13 (scan)

 134           LOAD_CONST              10 (<code object get at 0x7db29d602130, file "pydb_vm/io_layer/table.py", line 134>)
               MAKE_FUNCTION
               STORE_NAME              14 (get)

 142           LOAD_CONST              11 (<code object delete at 0x4beb4e0, file "pydb_vm/io_layer/table.py", line 142>)
               MAKE_FUNCTION
               STORE_NAME              15 (delete)

 153           LOAD_CONST              12 (<code object _delete_entry at 0x4c4b0a0, file "pydb_vm/io_layer/table.py", line 153>)
               MAKE_FUNCTION
               STORE_NAME              16 (_delete_entry)
               LOAD_CONST              13 (('root', 'view'))
               STORE_NAME              17 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              18 (__classdictcell__)
               LOAD_CONST              14 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x7db29e04ed30, file "pydb_vm/io_layer/table.py", line 35>:
 35           RESUME                   0

 36           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (view, root)
              SWAP                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               0 (view)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (root)
              LOAD_CONST               0 (None)
              RETURN_VALUE

Disassembly of <code object create at 0x7db29d660810, file "pydb_vm/io_layer/table.py", line 38>:
 38           RESUME                   0

 40           LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR                1 (allocate + NULL|self)
              CALL                     0
              STORE_FAST               2 (root)

 41           LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR                3 (write + NULL|self)
              LOAD_FAST_BORROW         2 (root)
              LOAD_GLOBAL              5 (directory_page + NULL)
              LOAD_FAST_BORROW         2 (root)
              LOAD_GLOBAL              6 (ROOT)
              CALL                     2
              CALL                     2
              POP_TOP

 42           LOAD_FAST_BORROW         0 (cls)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (tx, root)
              CALL                     2
              RETURN_VALUE

Disassembly of <code object directories at 0x7db29dffe1f0, file "pydb_vm/io_layer/table.py", line 44>:
  44           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0

  45           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (root)
               STORE_FAST               1 (number)

  46   L2:     LOAD_FAST_BORROW         1 (number)
               LOAD_GLOBAL              2 (END)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_FALSE      101 (to L5)
               NOT_TAKEN

  47           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                4 (view)
               LOAD_ATTR                7 (read + NULL|self)
               LOAD_FAST_BORROW         1 (number)
               CALL                     1
               STORE_FAST               2 (page)

  48           LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (number, self)
               LOAD_ATTR                0 (root)
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE        7 (to L3)
               NOT_TAKEN
               LOAD_GLOBAL              8 (ROOT)
               JUMP_FORWARD             5 (to L4)
       L3:     LOAD_GLOBAL             10 (BRANCH)
       L4:     STORE_FAST               3 (tag)

  49           LOAD_GLOBAL             13 (directory_fields + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 33 (page, number)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 48 (tag, self)
               LOAD_ATTR                4 (view)
               LOAD_ATTR               14 (page_count)
               CALL                     4
               UNPACK_SEQUENCE          3
               STORE_FAST_STORE_FAST   69 (link, _)
               STORE_FAST               6 (count)

  50           LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (number, page)
               LOAD_FAST_BORROW         6 (count)
               BUILD_TUPLE              3
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP

  51           LOAD_FAST                4 (link)
               STORE_FAST               1 (number)
               JUMP_BACKWARD          111 (to L2)

  46   L5:     LOAD_CONST               0 (None)
               RETURN_VALUE

  --   L6:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L6 -> L6 [0] lasti

Disassembly of <code object _space at 0x4c71590, file "pydb_vm/io_layer/table.py", line 53>:
 53           RESUME                   0

 55           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                1 (directories + NULL|self)
              CALL                     0
              GET_ITER
      L1:     FOR_ITER               105 (to L5)
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   35 (directory, page)
              STORE_FAST               4 (count)

 56           LOAD_GLOBAL              3 (range + NULL)
              LOAD_FAST_BORROW         4 (count)
              CALL                     1
              GET_ITER
      L2:     FOR_ITER                84 (to L4)
              STORE_FAST               5 (i)

 57           LOAD_GLOBAL              4 (DIRECTORY)
              LOAD_ATTR                6 (size)
              LOAD_FAST_BORROW         5 (i)
              LOAD_GLOBAL              8 (SPACE)
              LOAD_ATTR                6 (size)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               6 (pos)

 58           LOAD_GLOBAL              8 (SPACE)
              LOAD_ATTR               11 (unpack_from + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 54 (page, pos)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  120 (number, free)

 59           LOAD_FAST_BORROW_LOAD_FAST_BORROW 129 (free, required)
              COMPARE_OP             188 (bool(>=))
              POP_JUMP_IF_TRUE         3 (to L3)
              NOT_TAKEN
              JUMP_BACKWARD           78 (to L2)

 60   L3:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (directory, page)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 103 (pos, number)
              BUILD_TUPLE              4
              SWAP                     2
              POP_TOP
              SWAP                     2
              POP_TOP
              RETURN_VALUE

 56   L4:     END_FOR
              POP_ITER
              JUMP_BACKWARD          107 (to L1)

 55   L5:     END_FOR
              POP_ITER

 61           LOAD_FAST_CHECK          4 (count)
              LOAD_GLOBAL             12 (LIMIT)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE      102 (to L6)
              NOT_TAKEN

 62           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (view)
              LOAD_ATTR               17 (allocate + NULL|self)
              CALL                     0
              STORE_FAST               9 (following)

 63           LOAD_GLOBAL             19 (Struct + NULL)
              LOAD_CONST               1 ('<Q')
              CALL                     1
              LOAD_ATTR               21 (pack_into + NULL|self)
              LOAD_FAST_CHECK          3 (page)
              LOAD_SMALL_INT          16
              LOAD_FAST_BORROW         9 (following)
              CALL                     3
              POP_TOP

 64           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (view)
              LOAD_ATTR               23 (write + NULL|self)
              LOAD_FAST_CHECK          2 (directory)
              LOAD_FAST_BORROW         3 (page)
              CALL                     2
              POP_TOP

 65           LOAD_FAST                9 (following)
              LOAD_GLOBAL             25 (directory_page + NULL)
              LOAD_FAST_BORROW         9 (following)
              LOAD_GLOBAL             26 (BRANCH)
              CALL                     2
              LOAD_SMALL_INT           0
              STORE_FAST_STORE_FAST   67 (count, page)
              STORE_FAST               2 (directory)

 66   L6:     LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (view)
              LOAD_ATTR               17 (allocate + NULL|self)
              CALL                     0
              STORE_FAST               7 (number)

 67           LOAD_GLOBAL              4 (DIRECTORY)
              LOAD_ATTR                6 (size)
              LOAD_FAST_BORROW         4 (count)
              LOAD_GLOBAL              8 (SPACE)
              LOAD_ATTR                6 (size)
              BINARY_OP                5 (*)
              BINARY_OP                0 (+)
              STORE_FAST               6 (pos)

 68           LOAD_GLOBAL             19 (Struct + NULL)
              LOAD_CONST               2 ('<H')
              CALL                     1
              LOAD_ATTR               21 (pack_into + NULL|self)
              LOAD_FAST_CHECK          3 (page)
              LOAD_GLOBAL              4 (DIRECTORY)
              LOAD_ATTR                6 (size)
              LOAD_SMALL_INT           2
              BINARY_OP               10 (-)
              LOAD_FAST_BORROW         4 (count)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)
              CALL                     3
              POP_TOP

 69           LOAD_GLOBAL              8 (SPACE)
              LOAD_ATTR               21 (pack_into + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 54 (page, pos)
              LOAD_FAST_BORROW         7 (number)
              LOAD_GLOBAL             28 (PAGE_SIZE)
              LOAD_GLOBAL             30 (PAGE_HEADER)
              LOAD_ATTR                6 (size)
              BINARY_OP               10 (-)
              CALL                     4
              POP_TOP

 70           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               14 (view)
              LOAD_ATTR               23 (write + NULL|self)
              LOAD_FAST_CHECK          2 (directory)
              LOAD_FAST_BORROW         3 (page)
              CALL                     2
              POP_TOP

 71           LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (directory, page)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 103 (pos, number)
              BUILD_TUPLE              4
              RETURN_VALUE

Disassembly of <code object _store_entry at 0x4b9cd80, file "pydb_vm/io_layer/table.py", line 73>:
 73           RESUME                   0

 74           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                1 (_space + NULL|self)
              LOAD_GLOBAL              3 (len + NULL)
              LOAD_FAST_BORROW         2 (data)
              CALL                     1
              LOAD_GLOBAL              4 (SLOT)
              LOAD_ATTR                6 (size)
              BINARY_OP                0 (+)
              CALL                     1
              UNPACK_SEQUENCE          4
              STORE_FAST_STORE_FAST   52 (directory, page)
              STORE_FAST_STORE_FAST   86 (pos, number)

 75           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (view)
              LOAD_ATTR               11 (read + NULL|self)
              LOAD_FAST_BORROW         6 (number)
              CALL                     1
              STORE_FAST               7 (frame)

 76           LOAD_GLOBAL             13 (put + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 113 (frame, kind)
              LOAD_FAST_BORROW         2 (data)
              CALL                     3
              STORE_FAST               8 (slot)

 77           LOAD_GLOBAL             15 (read_page_header + NULL)
              LOAD_FAST_BORROW         7 (frame)
              CALL                     1
              STORE_FAST               9 (header)

 78           LOAD_FAST_BORROW         9 (header)
              LOAD_ATTR               16 (record_start)
              LOAD_GLOBAL             18 (PAGE_HEADER)
              LOAD_ATTR                6 (size)
              BINARY_OP               10 (-)
              LOAD_GLOBAL              4 (SLOT)
              LOAD_ATTR                6 (size)
              LOAD_FAST_BORROW         9 (header)
              LOAD_ATTR               20 (slot_count)
              BINARY_OP                5 (*)
              BINARY_OP               10 (-)
              STORE_FAST              10 (free)

 79           LOAD_GLOBAL             22 (SPACE)
              LOAD_ATTR               25 (pack_into + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 69 (page, pos)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 106 (number, free)
              CALL                     4
              POP_TOP

 80           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (view)
              LOAD_ATTR               27 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 103 (number, frame)
              CALL                     2
              POP_TOP

 81           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (view)
              LOAD_ATTR               27 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 52 (directory, page)
              CALL                     2
              POP_TOP

 82           LOAD_FAST_BORROW_LOAD_FAST_BORROW 104 (number, slot)
              BUILD_TUPLE              2
              RETURN_VALUE

Disassembly of <code object append at 0x4d1d050, file "pydb_vm/io_layer/table.py", line 84>:
  84            RESUME                   0

  85            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (view)
                LOAD_ATTR                3 (mutation + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     POP_TOP

  86            LOAD_GLOBAL              4 (VERSION)
                LOAD_ATTR                6 (pack)
                PUSH_NULL
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (view)
                LOAD_ATTR                8 (txid)
                LOAD_SMALL_INT           0
                CALL                     2
                STORE_FAST               2 (stamp)

  87            LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         1 (payload)
                CALL                     1
                LOAD_GLOBAL             12 (PAGE_SIZE)
                LOAD_GLOBAL             14 (PAGE_HEADER)
                LOAD_ATTR               16 (size)
                BINARY_OP               10 (-)
                LOAD_GLOBAL             18 (SLOT)
                LOAD_ATTR               16 (size)
                BINARY_OP               10 (-)
                LOAD_GLOBAL              4 (VERSION)
                LOAD_ATTR               16 (size)
                BINARY_OP               10 (-)
                COMPARE_OP              58 (bool(<=))
                POP_JUMP_IF_FALSE       39 (to L3)
                NOT_TAKEN

  88            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (_store_entry + NULL|self)
                LOAD_GLOBAL             22 (INLINE)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 33 (stamp, payload)
                BINARY_OP                0 (+)
                CALL                     2

  85    L2:     SWAP                     3
                SWAP                     2
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                RETURN_VALUE

  89    L3:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (_reserve_chunk + NULL|self)
                CALL                     0
                COPY                     1
                STORE_FAST_STORE_FAST   52 (first, current)

  90            LOAD_GLOBAL             27 (range + NULL)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         1 (payload)
                CALL                     1
                LOAD_GLOBAL             28 (CAPACITY)
                CALL                     3
                GET_ITER
        L4:     FOR_ITER               117 (to L7)
                STORE_FAST               5 (pos)

  91            LOAD_GLOBAL             31 (memoryview + NULL)
                LOAD_FAST_BORROW         1 (payload)
                CALL                     1
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 85 (pos, pos)
                LOAD_GLOBAL             28 (CAPACITY)
                BINARY_OP                0 (+)
                BINARY_SLICE
                STORE_FAST               6 (part)

  92            LOAD_FAST_BORROW         5 (pos)
                LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         6 (part)
                CALL                     1
                BINARY_OP                0 (+)
                LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         1 (payload)
                CALL                     1
                COMPARE_OP              18 (bool(<))
                POP_JUMP_IF_FALSE       17 (to L5)
                NOT_TAKEN
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (_reserve_chunk + NULL|self)
                CALL                     0
                JUMP_FORWARD             1 (to L6)
        L5:     LOAD_CONST               1 (None)
        L6:     STORE_FAST               7 (following)

  93            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (view)
                LOAD_ATTR               33 (write + NULL|self)
                LOAD_FAST_BORROW         4 (current)
                LOAD_GLOBAL             35 (overflow_page + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 71 (current, following)
                LOAD_FAST_BORROW         6 (part)
                CALL                     3
                CALL                     2
                POP_TOP

  94            LOAD_FAST                7 (following)
                STORE_FAST               4 (current)
                JUMP_BACKWARD          119 (to L4)

  90    L7:     END_FOR
                POP_ITER

  95            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (_store_entry + NULL|self)
                LOAD_GLOBAL             36 (POINTER)
                LOAD_FAST_BORROW         2 (stamp)
                LOAD_GLOBAL             38 (REFERENCE)
                LOAD_ATTR                6 (pack)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (first)
                LOAD_GLOBAL             11 (len + NULL)
                LOAD_FAST_BORROW         1 (payload)
                CALL                     1
                CALL                     2
                BINARY_OP                0 (+)
                CALL                     2

  85    L8:     SWAP                     3
                SWAP                     2
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                RETURN_VALUE
        L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L9 [2] lasti
  L3 to L8 -> L9 [2] lasti
  L9 to L11 -> L12 [4] lasti

Disassembly of <code object _reserve_chunk at 0x4cfa590, file "pydb_vm/io_layer/table.py", line 97>:
 97           RESUME                   0

 98           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              STORE_FAST               1 (tx)

 99           LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR                3 (read + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (root)
              CALL                     1
              STORE_FAST               2 (root)

100           LOAD_GLOBAL              7 (directory_fields + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 32 (root, self)
              LOAD_ATTR                4 (root)
              LOAD_GLOBAL              8 (ROOT)
              LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR               10 (page_count)
              CALL                     4
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   52 (_, head)
              STORE_FAST               3 (_)

101           LOAD_FAST_BORROW         4 (head)
              LOAD_GLOBAL             12 (END)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE       17 (to L1)
              NOT_TAKEN

102           LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR               15 (allocate + NULL|self)
              CALL                     0
              RETURN_VALUE

103   L1:     LOAD_GLOBAL             16 (FREE_PAGE)
              LOAD_ATTR               19 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR                3 (read + NULL|self)
              LOAD_FAST_BORROW         4 (head)
              CALL                     1
              CALL                     1
              UNPACK_SEQUENCE          4
              STORE_FAST_STORE_FAST   83 (page_id, _)
              STORE_FAST_STORE_FAST  103 (tag, link)

104           LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (page_id, head)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        41 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW         6 (tag)
              LOAD_CONST               0 (b'HFR1')
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        34 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 116 (link, head)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_TRUE        28 (to L2)
              NOT_TAKEN
              LOAD_FAST_BORROW         7 (link)
              LOAD_GLOBAL             12 (END)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       28 (to L3)
              NOT_TAKEN
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 113 (link, tx)
              LOAD_ATTR               10 (page_count)
              COMPARE_OP             188 (bool(>=))
              POP_JUMP_IF_FALSE       12 (to L3)
              NOT_TAKEN

105   L2:     LOAD_GLOBAL             21 (ValueError + NULL)
              LOAD_CONST               1 ('invalid free overflow page')
              CALL                     1
              RAISE_VARARGS            1

106   L3:     LOAD_GLOBAL             22 (LINK)
              LOAD_ATTR               25 (pack_into + NULL|self)
              LOAD_FAST_BORROW         2 (root)
              LOAD_GLOBAL             26 (FREE_HEAD)
              LOAD_FAST_BORROW         7 (link)
              CALL                     3
              POP_TOP

107           LOAD_FAST_BORROW         1 (tx)
              LOAD_ATTR               29 (write + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (root)
              LOAD_FAST_BORROW         2 (root)
              CALL                     2
              POP_TOP

108           LOAD_FAST_BORROW         4 (head)
              RETURN_VALUE

Disassembly of <code object _release_chunk at 0x4ca0d00, file "pydb_vm/io_layer/table.py", line 110>:
110           RESUME                   0

111           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              STORE_FAST               2 (tx)

112           LOAD_FAST_BORROW         2 (tx)
              LOAD_ATTR                3 (read + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (root)
              CALL                     1
              STORE_FAST               3 (root)

113           LOAD_GLOBAL              7 (directory_fields + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 48 (root, self)
              LOAD_ATTR                4 (root)
              LOAD_GLOBAL              8 (ROOT)
              LOAD_FAST_BORROW         2 (tx)
              LOAD_ATTR               10 (page_count)
              CALL                     4
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   69 (_, head)
              STORE_FAST               4 (_)

114           LOAD_GLOBAL             13 (bytearray + NULL)
              LOAD_GLOBAL             14 (PAGE_SIZE)
              CALL                     1
              STORE_FAST               6 (page)

115           LOAD_GLOBAL             16 (FREE_PAGE)
              LOAD_ATTR               19 (pack_into + NULL|self)
              LOAD_FAST_BORROW         6 (page)
              LOAD_SMALL_INT           0
              LOAD_FAST_BORROW         1 (number)
              LOAD_SMALL_INT           0
              LOAD_CONST               1 (b'HFR1')
              LOAD_FAST_BORROW         5 (head)
              CALL                     6
              POP_TOP

116           LOAD_FAST_BORROW         2 (tx)
              LOAD_ATTR               21 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 22 (number, page)
              CALL                     2
              POP_TOP

117           LOAD_GLOBAL             22 (LINK)
              LOAD_ATTR               19 (pack_into + NULL|self)
              LOAD_FAST_BORROW         3 (root)
              LOAD_GLOBAL             24 (FREE_HEAD)
              LOAD_FAST_BORROW         1 (number)
              CALL                     3
              POP_TOP

118           LOAD_FAST_BORROW         2 (tx)
              LOAD_ATTR               21 (write + NULL|self)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (root)
              LOAD_FAST_BORROW         3 (root)
              CALL                     2
              POP_TOP
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object scan at 0x4cc7440, file "pydb_vm/io_layer/table.py", line 120>:
 120            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

 122            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (directories + NULL|self)
                CALL                     0
                GET_ITER
        L2:     FOR_ITER               219 (to L10)
                UNPACK_SEQUENCE          3
                STORE_FAST_STORE_FAST   18 (_, page)
                STORE_FAST               3 (count)

 123            LOAD_GLOBAL              3 (range + NULL)
                LOAD_FAST_BORROW         3 (count)
                CALL                     1
                GET_ITER
        L3:     FOR_ITER               198 (to L9)
                STORE_FAST               4 (i)

 124            LOAD_GLOBAL              4 (SPACE)
                LOAD_ATTR                7 (unpack_from + NULL|self)
                LOAD_FAST_BORROW         2 (page)
                LOAD_GLOBAL              8 (DIRECTORY)
                LOAD_ATTR               10 (size)
                LOAD_FAST_BORROW         4 (i)
                LOAD_GLOBAL              4 (SPACE)
                LOAD_ATTR               10 (size)
                BINARY_OP                5 (*)
                BINARY_OP                0 (+)
                CALL                     2
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   81 (number, _)

 125            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               12 (view)
                LOAD_ATTR               15 (read + NULL|self)
                LOAD_FAST_BORROW         5 (number)
                CALL                     1
                STORE_FAST               6 (frame)

 126            LOAD_GLOBAL             17 (read_page_header + NULL)
                LOAD_FAST_BORROW         6 (frame)
                CALL                     1
                STORE_FAST               7 (header)

 127            LOAD_FAST_BORROW         7 (header)
                LOAD_ATTR               18 (page_id)
                LOAD_FAST_BORROW         5 (number)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L4)
                NOT_TAKEN

 128            LOAD_GLOBAL             21 (ValueError + NULL)
                LOAD_CONST               1 ('heap data page ID mismatch')
                CALL                     1
                RAISE_VARARGS            1

 129    L4:     LOAD_GLOBAL              3 (range + NULL)
                LOAD_FAST_BORROW         7 (header)
                LOAD_ATTR               22 (slot_count)
                CALL                     1
                GET_ITER
        L5:     FOR_ITER                38 (to L8)
                STORE_FAST               8 (slot)

 130            LOAD_GLOBAL             25 (row_at + NULL)
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               12 (view)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 104 (frame, slot)
                CALL                     3
                STORE_FAST               9 (payload)

 131            LOAD_FAST_BORROW         9 (payload)
        L6:     POP_JUMP_IF_NOT_NONE     3 (to L7)
                NOT_TAKEN
                JUMP_BACKWARD           31 (to L5)

 132    L7:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 88 (number, slot)
                BUILD_TUPLE              2
                LOAD_FAST_BORROW         9 (payload)
                BUILD_TUPLE              2
                YIELD_VALUE              0
                RESUME                   5
                POP_TOP
                JUMP_BACKWARD           40 (to L5)

 129    L8:     END_FOR
                POP_ITER
                JUMP_BACKWARD          200 (to L3)

 123    L9:     END_FOR
                POP_ITER
                JUMP_BACKWARD          221 (to L2)

 122   L10:     END_FOR
                POP_ITER
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L11:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L6 -> L11 [0] lasti
  L7 to L11 -> L11 [0] lasti

Disassembly of <code object get at 0x7db29d602130, file "pydb_vm/io_layer/table.py", line 134>:
134           RESUME                   0

136           LOAD_FAST_BORROW         1 (rid)
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   35 (number, slot)

137           LOAD_GLOBAL              1 (row_at + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (view)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (view)
              LOAD_ATTR                5 (read + NULL|self)
              LOAD_FAST_BORROW         2 (number)
              CALL                     1
              LOAD_FAST_BORROW         3 (slot)
              CALL                     3
              STORE_FAST               4 (row)

138           LOAD_FAST_BORROW         4 (row)
              POP_JUMP_IF_NOT_NONE    12 (to L1)
              NOT_TAKEN

139           LOAD_GLOBAL              7 (KeyError + NULL)
              LOAD_FAST_BORROW         1 (rid)
              CALL                     1
              RAISE_VARARGS            1

140   L1:     LOAD_FAST_BORROW         4 (row)
              RETURN_VALUE

Disassembly of <code object delete at 0x4beb4e0, file "pydb_vm/io_layer/table.py", line 142>:
 142            RESUME                   0

 143            LOAD_FAST_BORROW         1 (rid)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   35 (number, slot)

 144            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                0 (view)
                LOAD_ATTR                3 (mutation + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     POP_TOP

 145            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (directories + NULL|self)
                CALL                     0
                GET_ITER
        L2:     FOR_ITER               131 (to L8)
                UNPACK_SEQUENCE          3
                STORE_FAST_STORE_FAST   69 (directory, page)
                STORE_FAST               6 (count)

 146            LOAD_GLOBAL              7 (range + NULL)
                LOAD_FAST_BORROW         6 (count)
                CALL                     1
                GET_ITER
        L3:     FOR_ITER               110 (to L7)
                STORE_FAST               7 (i)

 147            LOAD_GLOBAL              8 (DIRECTORY)
                LOAD_ATTR               10 (size)
                LOAD_FAST_BORROW         7 (i)
                LOAD_GLOBAL             12 (SPACE)
                LOAD_ATTR               10 (size)
                BINARY_OP                5 (*)
                BINARY_OP                0 (+)
                STORE_FAST               8 (pos)

 148            LOAD_GLOBAL             12 (SPACE)
                LOAD_ATTR               15 (unpack_from + NULL|self)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 88 (page, pos)
                CALL                     2
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         2 (number)
                COMPARE_OP              88 (bool(==))
        L4:     POP_JUMP_IF_TRUE         3 (to L5)
                NOT_TAKEN
                JUMP_BACKWARD           82 (to L3)

 149    L5:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (_delete_entry + NULL|self)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 72 (directory, pos)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (number, slot)
                CALL                     4
                POP_TOP

 150            POP_TOP
                POP_TOP

 144    L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

 146    L7:     END_FOR
                POP_ITER
                JUMP_BACKWARD          133 (to L2)

 145    L8:     END_FOR
                POP_ITER

 151            LOAD_GLOBAL             19 (KeyError + NULL)
                LOAD_FAST_BORROW         1 (rid)
                CALL                     1
                RAISE_VARARGS            1

 144    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L4 -> L9 [2] lasti
  L5 to L6 -> L9 [2] lasti
  L7 to L9 -> L9 [2] lasti
  L9 to L11 -> L12 [4] lasti

Disassembly of <code object _delete_entry at 0x4c4b0a0, file "pydb_vm/io_layer/table.py", line 153>:
153           RESUME                   0

154           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR                3 (read + NULL|self)
              LOAD_FAST_BORROW         3 (number)
              CALL                     1
              STORE_FAST               5 (frame)

155           LOAD_GLOBAL              5 (entry + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (frame, slot)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  103 (kind, data)

156           LOAD_GLOBAL              7 (tombstone + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (frame, slot)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR                8 (txid)
              CALL                     3
              STORE_FAST               8 (compact)

157           LOAD_FAST_BORROW         6 (kind)
              LOAD_GLOBAL             10 (POINTER)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE      181 (to L4)
              NOT_TAKEN

158           LOAD_GLOBAL             13 (len + NULL)
              LOAD_FAST_BORROW         7 (data)
              CALL                     1
              LOAD_GLOBAL             14 (VERSION)
              LOAD_ATTR               16 (size)
              LOAD_GLOBAL             18 (REFERENCE)
              LOAD_ATTR               16 (size)
              BINARY_OP                0 (+)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

159           LOAD_GLOBAL             21 (ValueError + NULL)
              LOAD_CONST               0 ('invalid overflow reference')
              CALL                     1
              RAISE_VARARGS            1

160   L1:     LOAD_GLOBAL             18 (REFERENCE)
              LOAD_ATTR               22 (unpack_from)
              PUSH_NULL
              LOAD_FAST_BORROW         7 (data)
              LOAD_GLOBAL             14 (VERSION)
              LOAD_ATTR               16 (size)
              CALL                     2
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  154 (first, total)

161           LOAD_GLOBAL             25 (chain_pages + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 154 (first, total)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR                2 (read)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR               26 (page_count)
              CALL                     4
              GET_ITER
      L2:     FOR_ITER                22 (to L3)
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST  188 (chunk, _)

162           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               29 (_release_chunk + NULL|self)
              LOAD_FAST_BORROW        11 (chunk)
              CALL                     1
              POP_TOP
              JUMP_BACKWARD           24 (to L2)

161   L3:     END_FOR
              POP_ITER

163   L4:     LOAD_GLOBAL             31 (read_page_header + NULL)
              LOAD_FAST_BORROW         8 (compact)
              CALL                     1
              STORE_FAST              13 (header)

164           LOAD_FAST_BORROW        13 (header)
              LOAD_ATTR               32 (record_start)
              LOAD_GLOBAL             34 (PAGE_HEADER)
              LOAD_ATTR               16 (size)
              BINARY_OP               10 (-)
              LOAD_GLOBAL             36 (SLOT)
              LOAD_ATTR               16 (size)
              LOAD_FAST_BORROW        13 (header)
              LOAD_ATTR               38 (slot_count)
              BINARY_OP                5 (*)
              BINARY_OP               10 (-)
              STORE_FAST              14 (free)

165           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR                3 (read + NULL|self)
              LOAD_FAST_BORROW         1 (directory)
              CALL                     1
              STORE_FAST              15 (page)

166           LOAD_GLOBAL             40 (SPACE)
              LOAD_ATTR               43 (pack_into + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 242 (page, pos)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 62 (number, free)
              CALL                     4
              POP_TOP

167           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR               45 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 56 (number, compact)
              CALL                     2
              POP_TOP

168           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (view)
              LOAD_ATTR               45 (write + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 31 (directory, page)
              CALL                     2
              POP_TOP
              LOAD_CONST               1 (None)
              RETURN_VALUE

```

### pydb_vm/io_layer/wal.py

```text
  0           RESUME                   0

  1           LOAD_CONST               0 ('Checksummed page-image and commit records for the write-ahead log.')
              STORE_NAME               0 (__doc__)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (os)
              STORE_NAME               1 (os)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('contextmanager',))
              IMPORT_NAME              2 (contextlib)
              IMPORT_FROM              3 (contextmanager)
              STORE_NAME               3 (contextmanager)
              POP_TOP

  4           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              4 (tempfile)
              STORE_NAME               4 (tempfile)

  5           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('Path',))
              IMPORT_NAME              5 (pathlib)
              IMPORT_FROM              6 (Path)
              STORE_NAME               6 (Path)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('Struct',))
              IMPORT_NAME              7 (struct)
              IMPORT_FROM              8 (Struct)
              STORE_NAME               8 (Struct)
              POP_TOP

  7           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('crc32',))
              IMPORT_NAME              9 (zlib)
              IMPORT_FROM             10 (crc32)
              STORE_NAME              10 (crc32)
              POP_TOP

  9           LOAD_SMALL_INT           1
              LOAD_CONST               6 (('PAGE_SIZE',))
              IMPORT_NAME             11 (page)
              IMPORT_FROM             12 (PAGE_SIZE)
              STORE_NAME              12 (PAGE_SIZE)
              POP_TOP

 10           LOAD_SMALL_INT           1
              LOAD_CONST               7 (('write_page',))
              IMPORT_NAME             13 (pager)
              IMPORT_FROM             14 (write_page)
              STORE_NAME              14 (write_page)
              POP_TOP

 12           LOAD_NAME                8 (Struct)
              PUSH_NULL
              LOAD_CONST               8 ('<4sQI')
              CALL                     1
              STORE_NAME              15 (PREFIX)

 13           LOAD_NAME                8 (Struct)
              PUSH_NULL
              LOAD_CONST               9 ('<IQ')
              CALL                     1
              STORE_NAME              16 (PAGE_IDENTITY)

 14           LOAD_NAME                8 (Struct)
              PUSH_NULL
              LOAD_CONST              10 ('<I')
              CALL                     1
              STORE_NAME              17 (CHECKSUM)

 15           LOAD_CONST              11 (b'IMG1')
              LOAD_CONST              12 (b'CMT1')
              SWAP                     2
              STORE_NAME              18 (IMAGE)
              STORE_NAME              19 (COMMIT)

 18           LOAD_CONST              28 ((b'',))
              LOAD_CONST              13 (<code object __annotate__ at 0x7db29d621590, file "pydb_vm/io_layer/wal.py", line 18>)
              MAKE_FUNCTION
              LOAD_CONST              14 (<code object frame at 0x4c51ff0, file "pydb_vm/io_layer/wal.py", line 18>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              SET_FUNCTION_ATTRIBUTE   1 (defaults)
              STORE_NAME              20 (frame)

 27           LOAD_CONST              15 (<code object __annotate__ at 0x7db29d7fe830, file "pydb_vm/io_layer/wal.py", line 27>)
              MAKE_FUNCTION
              LOAD_CONST              16 (<code object decode_frame at 0x4bf74e0, file "pydb_vm/io_layer/wal.py", line 27>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              21 (decode_frame)

 40           LOAD_CONST              17 (<code object _pread at 0x7db29d7320d0, file "pydb_vm/io_layer/wal.py", line 40>)
              MAKE_FUNCTION
              STORE_NAME              22 (_pread)

 51           LOAD_CONST              18 (<code object __annotate__ at 0x7db29e04ed30, file "pydb_vm/io_layer/wal.py", line 51>)
              MAKE_FUNCTION
              LOAD_CONST              19 (<code object read_frame_at at 0x4b9cd80, file "pydb_vm/io_layer/wal.py", line 51>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              23 (read_frame_at)

 66           LOAD_CONST              29 ((None,))
              LOAD_CONST              20 (<code object __annotate__ at 0x7db29d7ea230, file "pydb_vm/io_layer/wal.py", line 66>)
              MAKE_FUNCTION
              LOAD_CONST              21 (<code object committed_transactions at 0x4b9fd80, file "pydb_vm/io_layer/wal.py", line 66>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              SET_FUNCTION_ATTRIBUTE   1 (defaults)
              STORE_NAME              24 (committed_transactions)

 88           LOAD_CONST              22 (<code object _pwrite_all at 0x7db29d78bc90, file "pydb_vm/io_layer/wal.py", line 88>)
              MAKE_FUNCTION
              STORE_NAME              25 (_pwrite_all)

 99           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              23 (<code object WalWriter at 0x7db29d7eb430, file "pydb_vm/io_layer/wal.py", line 99>)
              MAKE_FUNCTION
              LOAD_CONST              24 ('WalWriter')
              CALL                     2
              STORE_NAME              26 (WalWriter)

133           LOAD_CONST              25 (<code object replay at 0x7db29d78be00, file "pydb_vm/io_layer/wal.py", line 133>)
              MAKE_FUNCTION
              STORE_NAME              27 (replay)

144           LOAD_CONST              26 (<code object checkpoint at 0x4cf4f60, file "pydb_vm/io_layer/wal.py", line 144>)
              MAKE_FUNCTION
              STORE_NAME              28 (checkpoint)

167           LOAD_NAME                3 (contextmanager)

168           LOAD_CONST              27 (<code object open_wal at 0x4c70040, file "pydb_vm/io_layer/wal.py", line 167>)
              MAKE_FUNCTION

167           CALL                     0

168           STORE_NAME              29 (open_wal)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d621590, file "pydb_vm/io_layer/wal.py", line 18>:
 18           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('lsn')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('number')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               3 ('payload')
              LOAD_GLOBAL              2 (bytes)
              LOAD_CONST               4 ('return')
              LOAD_GLOBAL              2 (bytes)
              BUILD_MAP                4
              RETURN_VALUE

Disassembly of <code object frame at 0x4c51ff0, file "pydb_vm/io_layer/wal.py", line 18>:
 18           RESUME                   0

 19           LOAD_FAST_BORROW         0 (kind)
              LOAD_GLOBAL              0 (IMAGE)
              LOAD_GLOBAL              2 (COMMIT)
              BUILD_TUPLE              2
              CONTAINS_OP              1 (not in)
              POP_JUMP_IF_TRUE        34 (to L3)
              NOT_TAKEN
              LOAD_GLOBAL              5 (len + NULL)
              LOAD_FAST_BORROW         3 (payload)
              CALL                     1
              LOAD_FAST_BORROW         0 (kind)
              LOAD_GLOBAL              0 (IMAGE)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        7 (to L1)
              NOT_TAKEN
              LOAD_GLOBAL              6 (PAGE_SIZE)
              JUMP_FORWARD             1 (to L2)
      L1:     LOAD_SMALL_INT           0
      L2:     COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L4)
              NOT_TAKEN

 20   L3:     LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               1 ('invalid WAL record type or payload length')
              CALL                     1
              RAISE_VARARGS            1

 21   L4:     LOAD_SMALL_INT           0
              LOAD_FAST                1 (lsn)
              SWAP                     2
              COPY                     2
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE        8 (to L5)
              NOT_TAKEN
              LOAD_CONST               3 (18446744073709551616)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       21 (to L8)
              NOT_TAKEN
              JUMP_FORWARD             2 (to L6)
      L5:     POP_TOP
              JUMP_FORWARD            17 (to L8)
      L6:     LOAD_SMALL_INT           0
              LOAD_FAST                2 (number)
              SWAP                     2
              COPY                     2
              COMPARE_OP              58 (bool(<=))
              POP_JUMP_IF_FALSE        8 (to L7)
              NOT_TAKEN
              LOAD_CONST               4 (4294967296)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE        14 (to L9)
              NOT_TAKEN
              JUMP_FORWARD             1 (to L8)
      L7:     POP_TOP

 22   L8:     LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               2 ('WAL LSN or number out of range')
              CALL                     1
              RAISE_VARARGS            1

 23   L9:     LOAD_GLOBAL             10 (PREFIX)
              LOAD_ATTR               13 (pack + NULL|self)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (kind, lsn)
              LOAD_FAST_BORROW         2 (number)
              CALL                     3
              LOAD_FAST_BORROW         3 (payload)
              BINARY_OP                0 (+)
              STORE_FAST               4 (body)

 24           LOAD_FAST_BORROW         4 (body)
              LOAD_GLOBAL             14 (CHECKSUM)
              LOAD_ATTR               13 (pack + NULL|self)
              LOAD_GLOBAL             17 (crc32 + NULL)
              LOAD_FAST_BORROW         4 (body)
              CALL                     1
              CALL                     1
              BINARY_OP                0 (+)
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d7fe830, file "pydb_vm/io_layer/wal.py", line 27>:
 27           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('raw')
              LOAD_GLOBAL              0 (bytes)
              LOAD_CONST               2 ('return')
              LOAD_GLOBAL              2 (tuple)
              LOAD_GLOBAL              0 (bytes)
              LOAD_GLOBAL              4 (int)
              LOAD_GLOBAL              4 (int)
              LOAD_GLOBAL              0 (bytes)
              BUILD_TUPLE              4
              BINARY_OP               26 ([])
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object decode_frame at 0x4bf74e0, file "pydb_vm/io_layer/wal.py", line 27>:
 27           RESUME                   0

 28           LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         0 (raw)
              CALL                     1
              LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              LOAD_GLOBAL              6 (CHECKSUM)
              LOAD_ATTR                4 (size)
              BINARY_OP                0 (+)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       12 (to L1)
              NOT_TAKEN

 29           LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               0 ('short WAL record')
              CALL                     1
              RAISE_VARARGS            1

 30   L1:     LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR               11 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (raw)
              CALL                     1
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   18 (kind, lsn)
              STORE_FAST               3 (number)

 31           LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              LOAD_GLOBAL              6 (CHECKSUM)
              LOAD_ATTR                4 (size)
              BINARY_OP                0 (+)
              LOAD_FAST_BORROW         1 (kind)
              LOAD_GLOBAL             12 (IMAGE)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        7 (to L2)
              NOT_TAKEN
              LOAD_GLOBAL             14 (PAGE_SIZE)
              JUMP_FORWARD             1 (to L3)
      L2:     LOAD_SMALL_INT           0
      L3:     BINARY_OP                0 (+)
              STORE_FAST               4 (expected)

 32           LOAD_FAST_BORROW         1 (kind)
              LOAD_GLOBAL             12 (IMAGE)
              LOAD_GLOBAL             16 (COMMIT)
              BUILD_TUPLE              2
              CONTAINS_OP              1 (not in)
              POP_JUMP_IF_TRUE        25 (to L4)
              NOT_TAKEN
              LOAD_FAST_BORROW         2 (lsn)
              TO_BOOL
              POP_JUMP_IF_FALSE       17 (to L4)
              NOT_TAKEN
              LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         0 (raw)
              CALL                     1
              LOAD_FAST_BORROW         4 (expected)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L5)
              NOT_TAKEN

 33   L4:     LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               1 ('invalid WAL record')
              CALL                     1
              RAISE_VARARGS            1

 34   L5:     LOAD_GLOBAL             19 (memoryview + NULL)
              LOAD_FAST_BORROW         0 (raw)
              CALL                     1
              LOAD_CONST               2 (None)
              LOAD_GLOBAL              6 (CHECKSUM)
              LOAD_ATTR                4 (size)
              UNARY_NEGATIVE
              BINARY_SLICE
              STORE_FAST               5 (body)

 35           LOAD_GLOBAL              6 (CHECKSUM)
              LOAD_ATTR               11 (unpack_from + NULL|self)
              LOAD_FAST_BORROW         0 (raw)
              LOAD_GLOBAL              1 (len + NULL)
              LOAD_FAST_BORROW         5 (body)
              CALL                     1
              CALL                     2
              LOAD_SMALL_INT           0
              BINARY_OP               26 ([])
              LOAD_GLOBAL             21 (crc32 + NULL)
              LOAD_FAST_BORROW         5 (body)
              CALL                     1
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L6)
              NOT_TAKEN

 36           LOAD_GLOBAL              9 (ValueError + NULL)
              LOAD_CONST               3 ('WAL checksum mismatch')
              CALL                     1
              RAISE_VARARGS            1

 37   L6:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (kind, lsn)
              LOAD_FAST_BORROW         3 (number)
              LOAD_GLOBAL             23 (bytes + NULL)
              LOAD_FAST_BORROW         5 (body)
              LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              LOAD_CONST               2 (None)
              BINARY_SLICE
              CALL                     1
              BUILD_TUPLE              4
              RETURN_VALUE

Disassembly of <code object _pread at 0x7db29d7320d0, file "pydb_vm/io_layer/wal.py", line 40>:
 40           RESUME                   0

 42           LOAD_GLOBAL              1 (bytearray + NULL)
              CALL                     0
              STORE_FAST               3 (data)

 43   L1:     LOAD_GLOBAL              3 (len + NULL)
              LOAD_FAST_BORROW         3 (data)
              CALL                     1
              LOAD_FAST_BORROW         1 (size)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE       84 (to L3)
              NOT_TAKEN

 44           LOAD_GLOBAL              4 (os)
              LOAD_ATTR                6 (pread)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (fd, size)
              LOAD_GLOBAL              3 (len + NULL)
              LOAD_FAST_BORROW         3 (data)
              CALL                     1
              BINARY_OP               10 (-)
              LOAD_FAST_BORROW         2 (offset)
              LOAD_GLOBAL              3 (len + NULL)
              LOAD_FAST_BORROW         3 (data)
              CALL                     1
              BINARY_OP                0 (+)
              CALL                     3
              STORE_FAST               4 (chunk)

 45           LOAD_FAST_BORROW         4 (chunk)
              TO_BOOL
              POP_JUMP_IF_TRUE         2 (to L2)
              NOT_TAKEN

 46           JUMP_FORWARD            19 (to L3)

 47   L2:     LOAD_FAST_BORROW         3 (data)
              LOAD_ATTR                9 (extend + NULL|self)
              LOAD_FAST_BORROW         4 (chunk)
              CALL                     1
              POP_TOP
              JUMP_BACKWARD           99 (to L1)

 48   L3:     LOAD_GLOBAL             11 (bytes + NULL)
              LOAD_FAST_BORROW         3 (data)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29e04ed30, file "pydb_vm/io_layer/wal.py", line 51>:
 51           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              LOAD_CONST               2 ('offset')
              LOAD_GLOBAL              0 (int)
              BUILD_MAP                2
              RETURN_VALUE

Disassembly of <code object read_frame_at at 0x4b9cd80, file "pydb_vm/io_layer/wal.py", line 51>:
 51           RESUME                   0

 53           LOAD_GLOBAL              1 (_pread + NULL)
              LOAD_FAST_BORROW         0 (fd)
              LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              LOAD_FAST_BORROW         1 (offset)
              CALL                     3
              STORE_FAST               2 (header)

 54           LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         2 (header)
              CALL                     1
              LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN

 55           LOAD_CONST               1 (None)
              RETURN_VALUE

 56   L1:     LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                9 (unpack + NULL|self)
              LOAD_FAST_BORROW         2 (header)
              CALL                     1
              UNPACK_SEQUENCE          3
              STORE_FAST               3 (kind)
              POP_TOP
              STORE_FAST               4 (_)

 57           LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL             10 (IMAGE)
              LOAD_GLOBAL             12 (COMMIT)
              BUILD_TUPLE              2
              CONTAINS_OP              1 (not in)
              POP_JUMP_IF_FALSE       12 (to L2)
              NOT_TAKEN

 58           LOAD_GLOBAL             15 (ValueError + NULL)
              LOAD_CONST               2 ('unknown WAL record type')
              CALL                     1
              RAISE_VARARGS            1

 59   L2:     LOAD_GLOBAL             16 (CHECKSUM)
              LOAD_ATTR                4 (size)
              LOAD_FAST_BORROW         3 (kind)
              LOAD_GLOBAL             10 (IMAGE)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_FALSE        7 (to L3)
              NOT_TAKEN
              LOAD_GLOBAL             18 (PAGE_SIZE)
              JUMP_FORWARD             1 (to L4)
      L3:     LOAD_SMALL_INT           0
      L4:     BINARY_OP                0 (+)
              STORE_FAST               5 (size)

 60           LOAD_GLOBAL              1 (_pread + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 5 (fd, size)
              LOAD_FAST_BORROW         1 (offset)
              LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              BINARY_OP                0 (+)
              CALL                     3
              STORE_FAST               6 (tail)

 61           LOAD_GLOBAL              7 (len + NULL)
              LOAD_FAST_BORROW         6 (tail)
              CALL                     1
              LOAD_FAST_BORROW         5 (size)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_FALSE        3 (to L5)
              NOT_TAKEN

 62           LOAD_CONST               1 (None)
              RETURN_VALUE

 63   L5:     LOAD_GLOBAL             21 (decode_frame + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 38 (header, tail)
              BINARY_OP                0 (+)
              CALL                     1
              LOAD_FAST_BORROW         1 (offset)
              LOAD_GLOBAL              2 (PREFIX)
              LOAD_ATTR                4 (size)
              BINARY_OP                0 (+)
              LOAD_FAST_BORROW         5 (size)
              BINARY_OP                0 (+)
              BUILD_TUPLE              2
              RETURN_VALUE

Disassembly of <code object __annotate__ at 0x7db29d7ea230, file "pydb_vm/io_layer/wal.py", line 66>:
 66           RESUME                   0
              LOAD_FAST_BORROW         0 (format)
              LOAD_SMALL_INT           2
              COMPARE_OP             132 (>)
              POP_JUMP_IF_FALSE        3 (to L1)
              NOT_TAKEN
              LOAD_COMMON_CONSTANT     1 (NotImplementedError)
              RAISE_VARARGS            1
      L1:     LOAD_CONST               1 ('fd')
              LOAD_GLOBAL              0 (int)
              BUILD_MAP                1
              RETURN_VALUE

Disassembly of <code object committed_transactions at 0x4b9fd80, file "pydb_vm/io_layer/wal.py", line 66>:
  66            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

  68            LOAD_SMALL_INT           0
                COPY                     1
                STORE_FAST               2 (start)
                COPY                     1
                STORE_FAST               3 (offset)
                COPY                     1
                STORE_FAST_STORE_FAST   69 (previous_lsn, image_count)

  69    L2:     LOAD_FAST_BORROW         1 (limit)
                POP_JUMP_IF_NONE         7 (to L3)
                NOT_TAKEN
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 49 (offset, limit)
                COMPARE_OP              18 (bool(<))
                POP_JUMP_IF_FALSE      151 (to L10)
                NOT_TAKEN

  70    L3:     LOAD_GLOBAL              1 (read_frame_at + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (fd, offset)
                CALL                     2
                STORE_FAST               6 (item)

  71            LOAD_FAST_BORROW         6 (item)
                POP_JUMP_IF_NONE        19 (to L4)
                NOT_TAKEN
                LOAD_FAST_BORROW         1 (limit)
                POP_JUMP_IF_NONE        17 (to L5)
                NOT_TAKEN
                LOAD_FAST_BORROW         6 (item)
                LOAD_SMALL_INT           1
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         1 (limit)
                COMPARE_OP             148 (bool(>))
                POP_JUMP_IF_FALSE        3 (to L5)
                NOT_TAKEN

  72    L4:     LOAD_CONST               1 (None)
                RETURN_VALUE

  73    L5:     LOAD_FAST_BORROW         6 (item)
                UNPACK_SEQUENCE          2
                UNPACK_SEQUENCE          4
                STORE_FAST_STORE_FAST  120 (kind, lsn)
                STORE_FAST_STORE_FAST  154 (number, payload)
                STORE_FAST               3 (offset)

  74            LOAD_FAST_BORROW_LOAD_FAST_BORROW 132 (lsn, previous_lsn)
                COMPARE_OP              58 (bool(<=))
                POP_JUMP_IF_FALSE       12 (to L6)
                NOT_TAKEN

  75            LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               2 ('WAL LSNs must increase')
                CALL                     1
                RAISE_VARARGS            1

  76    L6:     LOAD_FAST                8 (lsn)
                STORE_FAST               4 (previous_lsn)

  77            LOAD_FAST_BORROW         7 (kind)
                LOAD_GLOBAL              4 (IMAGE)
                COMPARE_OP              88 (bool(==))
                POP_JUMP_IF_FALSE       50 (to L8)
                NOT_TAKEN

  78            LOAD_GLOBAL              6 (PAGE_IDENTITY)
                LOAD_ATTR                9 (unpack_from + NULL|self)
                LOAD_FAST_BORROW        10 (payload)
                CALL                     1
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 152 (number, lsn)
                BUILD_TUPLE              2
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L7)
                NOT_TAKEN

  79            LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               3 ('WAL page identity mismatch')
                CALL                     1
                RAISE_VARARGS            1

  80    L7:     LOAD_FAST_BORROW         5 (image_count)
                LOAD_SMALL_INT           1
                BINARY_OP               13 (+=)
                STORE_FAST               5 (image_count)
                JUMP_BACKWARD          132 (to L2)

  82    L8:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 149 (number, image_count)
                COMPARE_OP             119 (bool(!=))
                POP_JUMP_IF_FALSE       12 (to L9)
                NOT_TAKEN

  83            LOAD_GLOBAL              3 (ValueError + NULL)
                LOAD_CONST               4 ('WAL commit page count mismatch')
                CALL                     1
                RAISE_VARARGS            1

  84    L9:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 130 (lsn, start)
                LOAD_FAST_BORROW         3 (offset)
                BUILD_TUPLE              3
                YIELD_VALUE              0
                RESUME                   5
                POP_TOP

  85            LOAD_FAST                3 (offset)
                LOAD_SMALL_INT           0
                STORE_FAST_STORE_FAST   82 (image_count, start)
                JUMP_BACKWARD          160 (to L2)

  69   L10:     LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L11:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L11 -> L11 [0] lasti

Disassembly of <code object _pwrite_all at 0x7db29d78bc90, file "pydb_vm/io_layer/wal.py", line 88>:
 88           RESUME                   0

 89           LOAD_GLOBAL              1 (memoryview + NULL)
              LOAD_FAST_BORROW         1 (raw)
              CALL                     1
              STORE_FAST               3 (remaining)

 90   L1:     LOAD_FAST_BORROW         3 (remaining)
              TO_BOOL
              POP_JUMP_IF_FALSE       57 (to L3)
              NOT_TAKEN

 91           LOAD_GLOBAL              2 (os)
              LOAD_ATTR                4 (pwrite)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (fd, remaining)
              LOAD_FAST_BORROW         2 (offset)
              CALL                     3
              STORE_FAST               4 (written)

 92           LOAD_FAST_BORROW         4 (written)
              TO_BOOL
              POP_JUMP_IF_TRUE        12 (to L2)
              NOT_TAKEN

 93           LOAD_GLOBAL              7 (OSError + NULL)
              LOAD_CONST               0 ('short WAL write without progress')
              CALL                     1
              RAISE_VARARGS            1

 94   L2:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 36 (offset, written)
              BINARY_OP               13 (+=)
              STORE_FAST               2 (offset)

 95           LOAD_FAST_BORROW_LOAD_FAST_BORROW 52 (remaining, written)
              LOAD_CONST               1 (None)
              BINARY_SLICE
              STORE_FAST               3 (remaining)
              JUMP_BACKWARD           64 (to L1)

 96   L3:     LOAD_FAST_BORROW         2 (offset)
              RETURN_VALUE

Disassembly of <code object WalWriter at 0x7db29d7eb430, file "pydb_vm/io_layer/wal.py", line 99>:
  --           MAKE_CELL                0 (__classdict__)

  99           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('WalWriter')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          99
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

 100           LOAD_CONST               1 ('Own appends to a non-O_APPEND descriptor under an external writer lock.')
               STORE_NAME               4 (__doc__)

 102           LOAD_CONST               2 (<code object __init__ at 0x4ca3390, file "pydb_vm/io_layer/wal.py", line 102>)
               MAKE_FUNCTION
               STORE_NAME               5 (__init__)

 112           LOAD_CONST               3 (<code object commit at 0x4c4ad30, file "pydb_vm/io_layer/wal.py", line 112>)
               MAKE_FUNCTION
               STORE_NAME               6 (commit)
               LOAD_CONST               4 (('end', 'fd', 'lsn', 'ready'))
               STORE_NAME               7 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               8 (__classdictcell__)
               LOAD_CONST               5 (None)
               RETURN_VALUE

Disassembly of <code object __init__ at 0x4ca3390, file "pydb_vm/io_layer/wal.py", line 102>:
102           RESUME                   0

103           LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (fd, self)
              STORE_ATTR               0 (fd)

104           LOAD_SMALL_INT           0
              COPY                     1
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (lsn)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               2 (end)

105           LOAD_GLOBAL              7 (committed_transactions + NULL)
              LOAD_FAST_BORROW         1 (fd)
              CALL                     1
              GET_ITER
      L1:     FOR_ITER                16 (to L2)
              UNPACK_SEQUENCE          3
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               1 (lsn)
              STORE_FAST_LOAD_FAST    32 (_, self)
              STORE_ATTR               2 (end)

106           JUMP_BACKWARD           18 (to L1)

105   L2:     END_FOR
              POP_ITER

107           LOAD_GLOBAL              8 (os)
              LOAD_ATTR               10 (fstat)
              PUSH_NULL
              LOAD_FAST_BORROW         1 (fd)
              CALL                     1
              LOAD_ATTR               12 (st_size)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (end)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       55 (to L3)
              NOT_TAKEN

108           LOAD_GLOBAL              8 (os)
              LOAD_ATTR               14 (ftruncate)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 16 (fd, self)
              LOAD_ATTR                4 (end)
              CALL                     2
              POP_TOP

109           LOAD_GLOBAL              8 (os)
              LOAD_ATTR               16 (fsync)
              PUSH_NULL
              LOAD_FAST_BORROW         1 (fd)
              CALL                     1
              POP_TOP

110   L3:     LOAD_CONST               1 (True)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               9 (ready)
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object commit at 0x4c4ad30, file "pydb_vm/io_layer/wal.py", line 112>:
112           RESUME                   0

114           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (ready)
              TO_BOOL
              POP_JUMP_IF_TRUE        12 (to L1)
              NOT_TAKEN

115           LOAD_GLOBAL              3 (RuntimeError + NULL)
              LOAD_CONST               1 ('reopen WAL after failed commit')
              CALL                     1
              RAISE_VARARGS            1

116   L1:     LOAD_CONST               2 (False)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               0 (ready)

117           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (end)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                6 (lsn)
              LOAD_SMALL_INT           0
              STORE_FAST_STORE_FAST   67 (count, lsn)
              STORE_FAST               2 (pos)

118           LOAD_FAST_BORROW         1 (pages)
              GET_ITER
      L2:     FOR_ITER               158 (to L5)
              UNPACK_SEQUENCE          2
              STORE_FAST_STORE_FAST   86 (page_id, page)

119           LOAD_GLOBAL              9 (len + NULL)
              LOAD_FAST_BORROW         6 (page)
              CALL                     1
              LOAD_GLOBAL             10 (PAGE_SIZE)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_TRUE        35 (to L3)
              NOT_TAKEN
              LOAD_GLOBAL             12 (int)
              LOAD_ATTR               15 (from_bytes + NULL|self)
              LOAD_FAST_BORROW         6 (page)
              LOAD_CONST               3 (slice(None, 4, None))
              BINARY_OP               26 ([])
              LOAD_CONST               4 ('little')
              CALL                     2
              LOAD_FAST_BORROW         5 (page_id)
              COMPARE_OP             119 (bool(!=))
              POP_JUMP_IF_FALSE       12 (to L4)
              NOT_TAKEN

120   L3:     LOAD_GLOBAL             17 (ValueError + NULL)
              LOAD_CONST               5 ('WAL image has invalid size or page ID')
              CALL                     1
              RAISE_VARARGS            1

121   L4:     LOAD_GLOBAL             19 (bytearray + NULL)
              LOAD_FAST_BORROW         6 (page)
              CALL                     1
              STORE_FAST               7 (image)

122           LOAD_FAST_BORROW         3 (lsn)
              LOAD_SMALL_INT           1
              BINARY_OP               13 (+=)
              STORE_FAST               3 (lsn)

123           LOAD_FAST_BORROW         3 (lsn)
              LOAD_ATTR               21 (to_bytes + NULL|self)
              LOAD_SMALL_INT           8
              LOAD_CONST               4 ('little')
              CALL                     2
              LOAD_FAST_BORROW         7 (image)
              LOAD_CONST               6 (slice(4, 12, None))
              STORE_SUBSCR

124           LOAD_GLOBAL             23 (_pwrite_all + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               24 (fd)
              LOAD_GLOBAL             27 (frame + NULL)
              LOAD_GLOBAL             28 (IMAGE)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 53 (lsn, page_id)
              LOAD_FAST_BORROW         7 (image)
              CALL                     4
              LOAD_FAST_BORROW         2 (pos)
              CALL                     3
              STORE_FAST               2 (pos)

125           LOAD_FAST_BORROW         4 (count)
              LOAD_SMALL_INT           1
              BINARY_OP               13 (+=)
              STORE_FAST               4 (count)
              JUMP_BACKWARD          160 (to L2)

118   L5:     END_FOR
              POP_ITER

126           LOAD_FAST_BORROW         3 (lsn)
              LOAD_SMALL_INT           1
              BINARY_OP                0 (+)
              STORE_FAST               8 (commit_lsn)

127           LOAD_GLOBAL             23 (_pwrite_all + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               24 (fd)
              LOAD_GLOBAL             27 (frame + NULL)
              LOAD_GLOBAL             30 (COMMIT)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 132 (commit_lsn, count)
              CALL                     3
              LOAD_FAST_BORROW         2 (pos)
              CALL                     3
              STORE_FAST               2 (pos)

128           LOAD_GLOBAL             32 (os)
              LOAD_ATTR               34 (fsync)
              PUSH_NULL
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               24 (fd)
              CALL                     1
              POP_TOP

129           LOAD_FAST_BORROW_LOAD_FAST_BORROW 130 (commit_lsn, pos)
              LOAD_CONST               7 (True)
              SWAP                     3
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               3 (lsn)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               2 (end)
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               0 (ready)

130           LOAD_FAST_BORROW         8 (commit_lsn)
              RETURN_VALUE

Disassembly of <code object replay at 0x7db29d78be00, file "pydb_vm/io_layer/wal.py", line 133>:
133           RESUME                   0

135           LOAD_SMALL_INT           0
              STORE_FAST               2 (last_lsn)

136           LOAD_GLOBAL              1 (committed_transactions + NULL)
              LOAD_FAST_BORROW         0 (wal_fd)
              CALL                     1
              GET_ITER
      L1:     FOR_ITER                56 (to L5)
              UNPACK_SEQUENCE          3
              STORE_FAST_STORE_FAST   35 (last_lsn, pos)
              STORE_FAST               4 (end)

137   L2:     LOAD_FAST_BORROW_LOAD_FAST_BORROW 52 (pos, end)
              COMPARE_OP              18 (bool(<))
              POP_JUMP_IF_TRUE         3 (to L3)
              NOT_TAKEN
              JUMP_BACKWARD           14 (to L1)

138   L3:     LOAD_GLOBAL              3 (read_frame_at + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (wal_fd, pos)
              CALL                     2
              UNPACK_SEQUENCE          2
              UNPACK_SEQUENCE          4
              STORE_FAST_STORE_FAST   86 (kind, _)
              STORE_FAST_STORE_FAST  120 (page_id, image)
              STORE_FAST               3 (pos)

139           LOAD_FAST_BORROW         5 (kind)
              LOAD_GLOBAL              4 (IMAGE)
              COMPARE_OP              88 (bool(==))
              POP_JUMP_IF_TRUE         3 (to L4)
              NOT_TAKEN
              JUMP_BACKWARD           38 (to L2)

140   L4:     LOAD_GLOBAL              7 (write_page + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 23 (db_fd, page_id)
              LOAD_FAST_BORROW         8 (image)
              CALL                     3
              POP_TOP
              JUMP_BACKWARD           52 (to L2)

136   L5:     END_FOR
              POP_ITER

141           LOAD_FAST_BORROW         2 (last_lsn)
              RETURN_VALUE

Disassembly of <code object checkpoint at 0x4cf4f60, file "pydb_vm/io_layer/wal.py", line 144>:
 144            RESUME                   0

 146            LOAD_GLOBAL              1 (Path + NULL)
                LOAD_FAST_BORROW         0 (wal_path)
                CALL                     1
                STORE_FAST               2 (path)

 147            LOAD_FAST_BORROW         2 (path)
                LOAD_ATTR                3 (open + NULL|self)
                LOAD_CONST               1 ('rb')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               3 (wal)

 148            LOAD_GLOBAL              5 (replay + NULL)
                LOAD_FAST_BORROW         3 (wal)
                LOAD_ATTR                7 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         1 (db_fd)
                CALL                     2
                STORE_FAST               4 (lsn)

 147    L2:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

 149    L3:     LOAD_GLOBAL              8 (os)
                LOAD_ATTR               10 (fsync)
                PUSH_NULL
                LOAD_FAST_BORROW         1 (db_fd)
                CALL                     1
                POP_TOP

 150            LOAD_GLOBAL              8 (os)
                LOAD_ATTR                2 (open)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (path)
                LOAD_ATTR               12 (parent)
                LOAD_GLOBAL              8 (os)
                LOAD_ATTR               14 (O_RDONLY)
                LOAD_GLOBAL              8 (os)
                LOAD_ATTR               16 (O_DIRECTORY)
                BINARY_OP                7 (|)
                CALL                     2
                STORE_FAST               5 (directory)

 151            NOP

 152    L4:     LOAD_GLOBAL             18 (tempfile)
                LOAD_ATTR               20 (NamedTemporaryFile)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (path)
                LOAD_ATTR               12 (parent)
                LOAD_CONST               3 (False)
                LOAD_CONST               4 (('dir', 'delete'))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               6 (anchor)

 153            LOAD_GLOBAL              1 (Path + NULL)
                LOAD_FAST_BORROW         6 (anchor)
                LOAD_ATTR               22 (name)
                CALL                     1
                STORE_FAST               7 (temporary)

 154    L6:     NOP

 155    L7:     LOAD_FAST_CHECK          4 (lsn)
                TO_BOOL
                POP_JUMP_IF_FALSE       43 (to L8)
                NOT_TAKEN

 156            LOAD_GLOBAL             25 (_pwrite_all + NULL)
                LOAD_FAST_BORROW         6 (anchor)
                LOAD_ATTR                7 (fileno + NULL|self)
                CALL                     0
                LOAD_GLOBAL             27 (frame + NULL)
                LOAD_GLOBAL             28 (COMMIT)
                LOAD_FAST_BORROW         4 (lsn)
                LOAD_SMALL_INT           0
                CALL                     3
                LOAD_SMALL_INT           0
                CALL                     3
                POP_TOP

 157    L8:     LOAD_GLOBAL              8 (os)
                LOAD_ATTR               10 (fsync)
                PUSH_NULL
                LOAD_FAST_BORROW         6 (anchor)
                LOAD_ATTR                7 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                POP_TOP

 158            LOAD_GLOBAL              8 (os)
                LOAD_ATTR               30 (replace)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 114 (temporary, path)
                CALL                     2
                POP_TOP

 159            LOAD_GLOBAL              8 (os)
                LOAD_ATTR               10 (fsync)
                PUSH_NULL
                LOAD_FAST_BORROW         5 (directory)
                CALL                     1
                POP_TOP

 161    L9:     LOAD_FAST_BORROW         7 (temporary)
                LOAD_ATTR               33 (unlink + NULL|self)
                LOAD_CONST               5 (True)
                LOAD_CONST               6 (('missing_ok',))
                CALL_KW                  1
                POP_TOP
       L10:     NOP

 152   L11:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

 163   L12:     LOAD_GLOBAL              8 (os)
                LOAD_ATTR               34 (close)
                PUSH_NULL
                LOAD_FAST_BORROW         5 (directory)
                CALL                     1
                POP_TOP

 164            LOAD_FAST_CHECK          4 (lsn)
                RETURN_VALUE

 147   L13:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L14)
                NOT_TAKEN
                RERAISE                  2
       L14:     POP_TOP
       L15:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 354 (to L3)

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L17:     PUSH_EXC_INFO

 161            LOAD_FAST                7 (temporary)
                LOAD_ATTR               33 (unlink + NULL|self)
                LOAD_CONST               5 (True)
                LOAD_CONST               6 (('missing_ok',))
                CALL_KW                  1
                POP_TOP
                RERAISE                  0

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 152   L19:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L20)
                NOT_TAKEN
                RERAISE                  2
       L20:     POP_TOP
       L21:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 83 (to L12)

  --   L22:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L23:     PUSH_EXC_INFO

 163            LOAD_GLOBAL              8 (os)
                LOAD_ATTR               34 (close)
                PUSH_NULL
                LOAD_FAST                5 (directory)
                CALL                     1
                POP_TOP
                RERAISE                  0

  --   L24:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L13 [2] lasti
  L4 to L5 -> L23 [0]
  L5 to L6 -> L19 [2] lasti
  L7 to L9 -> L17 [2]
  L9 to L10 -> L19 [2] lasti
  L11 to L12 -> L23 [0]
  L13 to L15 -> L16 [4] lasti
  L17 to L18 -> L18 [3] lasti
  L18 to L19 -> L19 [2] lasti
  L19 to L21 -> L22 [4] lasti
  L21 to L23 -> L23 [0]
  L23 to L24 -> L24 [1] lasti

Disassembly of <code object open_wal at 0x4c70040, file "pydb_vm/io_layer/wal.py", line 167>:
 167            RETURN_GENERATOR
                POP_TOP
        L1:     RESUME                   0

 170            LOAD_GLOBAL              1 (Path + NULL)
                LOAD_FAST_BORROW         0 (path)
                CALL                     1
                STORE_FAST               0 (path)

 171            LOAD_GLOBAL              2 (os)
                LOAD_ATTR                4 (open)
                PUSH_NULL
                LOAD_FAST_BORROW         0 (path)
                LOAD_GLOBAL              2 (os)
                LOAD_ATTR                6 (O_RDWR)
                LOAD_GLOBAL              2 (os)
                LOAD_ATTR                8 (O_CREAT)
                BINARY_OP                7 (|)
                LOAD_CONST               1 (384)
                CALL                     3
                STORE_FAST               1 (fd)

 172    L2:     NOP

 173    L3:     LOAD_GLOBAL              2 (os)
                LOAD_ATTR                4 (open)
                PUSH_NULL
                LOAD_FAST_BORROW         0 (path)
                LOAD_ATTR               10 (parent)
                LOAD_GLOBAL              2 (os)
                LOAD_ATTR               12 (O_RDONLY)
                LOAD_GLOBAL              2 (os)
                LOAD_ATTR               14 (O_DIRECTORY)
                BINARY_OP                7 (|)
                CALL                     2
                STORE_FAST               2 (directory)

 174    L4:     NOP

 175    L5:     LOAD_GLOBAL              2 (os)
                LOAD_ATTR               16 (fsync)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (directory)
                CALL                     1
                POP_TOP

 177    L6:     LOAD_GLOBAL              2 (os)
                LOAD_ATTR               18 (close)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (directory)
                CALL                     1
                POP_TOP

 178            LOAD_GLOBAL             21 (WalWriter + NULL)
                LOAD_FAST_BORROW         1 (fd)
                CALL                     1
                YIELD_VALUE              0
                RESUME                   1
                POP_TOP

 180    L7:     LOAD_GLOBAL              2 (os)
                LOAD_ATTR               18 (close)
                PUSH_NULL
                LOAD_FAST_BORROW         1 (fd)
                CALL                     1
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --    L8:     PUSH_EXC_INFO

 177            LOAD_GLOBAL              2 (os)
                LOAD_ATTR               18 (close)
                PUSH_NULL
                LOAD_FAST                2 (directory)
                CALL                     1
                POP_TOP
                RERAISE                  0

  --    L9:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L10:     PUSH_EXC_INFO

 180            LOAD_GLOBAL              2 (os)
                LOAD_ATTR               18 (close)
                PUSH_NULL
                LOAD_FAST                1 (fd)
                CALL                     1
                POP_TOP
                RERAISE                  0

  --   L11:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
       L12:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L12 [0] lasti
  L3 to L4 -> L10 [0]
  L5 to L6 -> L8 [0]
  L6 to L7 -> L10 [0]
  L7 to L8 -> L12 [0] lasti
  L8 to L9 -> L9 [1] lasti
  L9 to L10 -> L10 [0]
  L10 to L11 -> L11 [1] lasti
  L11 to L12 -> L12 [0] lasti

```

### tests/test_btree.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (unittest)
              STORE_NAME               0 (unittest)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('partial',))
              IMPORT_NAME              1 (functools)
              IMPORT_FROM              2 (partial)
              STORE_NAME               2 (partial)
              POP_TOP

  4           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('TemporaryFile',))
              IMPORT_NAME              3 (tempfile)
              IMPORT_FROM              4 (TemporaryFile)
              STORE_NAME               4 (TemporaryFile)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('SimpleNamespace',))
              IMPORT_NAME              5 (types)
              IMPORT_FROM              6 (SimpleNamespace)
              STORE_NAME               6 (SimpleNamespace)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('allocate_page', 'read_page', 'write_page'))
              IMPORT_NAME              7 (pydb_vm.io_layer.pager)
              IMPORT_FROM              8 (allocate_page)
              STORE_NAME               8 (allocate_page)
              IMPORT_FROM              9 (read_page)
              STORE_NAME               9 (read_page)
              IMPORT_FROM             10 (write_page)
              STORE_NAME              10 (write_page)
              POP_TOP

  7           LOAD_SMALL_INT           0
              LOAD_CONST               6 (('BPlusTree', 'META'))
              IMPORT_NAME             11 (pydb_vm.index.btree)
              IMPORT_FROM             12 (BPlusTree)
              STORE_NAME              12 (BPlusTree)
              IMPORT_FROM             13 (META)
              STORE_NAME              13 (META)
              POP_TOP

  8           LOAD_SMALL_INT           0
              LOAD_CONST               7 (('BRANCH', 'LEAF', 'MAX_FANOUT', 'Node'))
              IMPORT_NAME             14 (pydb_vm.index.node)
              IMPORT_FROM             15 (BRANCH)
              STORE_NAME              15 (BRANCH)
              IMPORT_FROM             16 (LEAF)
              STORE_NAME              16 (LEAF)
              IMPORT_FROM             17 (MAX_FANOUT)
              STORE_NAME              17 (MAX_FANOUT)
              IMPORT_FROM             18 (Node)
              STORE_NAME              18 (Node)
              POP_TOP

 11           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               8 (<code object NodeTests at 0x7db29e04ed30, file "tests/test_btree.py", line 11>)
              MAKE_FUNCTION
              LOAD_CONST               9 ('NodeTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               38 (TestCase)
              CALL                     3
              STORE_NAME              20 (NodeTests)

 28           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              10 (<code object TreeTests at 0x7db29d644030, file "tests/test_btree.py", line 28>)
              MAKE_FUNCTION
              LOAD_CONST              11 ('TreeTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               38 (TestCase)
              CALL                     3
              STORE_NAME              21 (TreeTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object NodeTests at 0x7db29e04ed30, file "tests/test_btree.py", line 11>:
  --           MAKE_CELL                0 (__classdict__)

  11           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('NodeTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          11
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  12           LOAD_CONST               1 (<code object test_binary_nodes at 0x4c1d3d0, file "tests/test_btree.py", line 12>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_binary_nodes)

  18           LOAD_CONST               2 (<code object test_open_metadata_and_reject_damaged_root at 0x4c2d1a0, file "tests/test_btree.py", line 18>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_open_metadata_and_reject_damaged_root)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_binary_nodes at 0x4c1d3d0, file "tests/test_btree.py", line 12>:
  12           RESUME                   0

  13           LOAD_GLOBAL              1 (Node + NULL)
               LOAD_GLOBAL              2 (LEAF)
               LOAD_CONST               2 ((-5, 0))
               LOAD_CONST               3 ((7, 11))
               BUILD_LIST               2
               LOAD_SMALL_INT           2
               LOAD_SMALL_INT           9
               CALL                     4
               LOAD_GLOBAL              1 (Node + NULL)
               LOAD_GLOBAL              4 (BRANCH)
               LOAD_CONST               4 ((4, 6, 8))
               BUILD_LIST               1
               CALL                     2
               BUILD_TUPLE              2
               GET_ITER
       L1:     FOR_ITER                60 (to L2)
               STORE_FAST               1 (node)

  14           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                7 (assertEqual + NULL|self)
               LOAD_GLOBAL              0 (Node)
               LOAD_ATTR                8 (decode)
               PUSH_NULL
               LOAD_FAST_BORROW         1 (node)
               LOAD_ATTR               11 (encode + NULL|self)
               CALL                     0
               LOAD_GLOBAL             12 (MAX_FANOUT)
               CALL                     2
               LOAD_FAST_BORROW         1 (node)
               CALL                     2
               POP_TOP
               JUMP_BACKWARD           62 (to L1)

  13   L2:     END_FOR
               POP_ITER

  15           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               15 (assertRaises + NULL|self)
               LOAD_GLOBAL             16 (ValueError)
               CALL                     1
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L3:     POP_TOP

  16           LOAD_GLOBAL              0 (Node)
               LOAD_ATTR                8 (decode)
               PUSH_NULL
               LOAD_GLOBAL              1 (Node + NULL)
               LOAD_GLOBAL              2 (LEAF)
               LOAD_CONST               5 ((2, 1))
               LOAD_CONST               6 ((1, 1))
               BUILD_LIST               2
               CALL                     2
               LOAD_ATTR               11 (encode + NULL|self)
               CALL                     0
               LOAD_SMALL_INT           4
               CALL                     2
               POP_TOP

  15   L4:     LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               CALL                     3
               POP_TOP
               LOAD_CONST               1 (None)
               RETURN_VALUE
       L5:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L6)
               NOT_TAKEN
               RERAISE                  2
       L6:     POP_TOP
       L7:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L8:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L3 to L4 -> L5 [2] lasti
  L5 to L7 -> L8 [4] lasti

Disassembly of <code object test_open_metadata_and_reject_damaged_root at 0x4c2d1a0, file "tests/test_btree.py", line 18>:
  18           RESUME                   0

  19           LOAD_GLOBAL              0 (META)
               LOAD_ATTR                2 (pack)
               PUSH_NULL
               LOAD_SMALL_INT           0
               LOAD_SMALL_INT           0
               LOAD_CONST               1 (b'BPT1')
               LOAD_SMALL_INT           3
               LOAD_SMALL_INT           1
               LOAD_SMALL_INT           0
               CALL                     6
               LOAD_GLOBAL              5 (bytes + NULL)
               LOAD_CONST               2 (4096)
               LOAD_GLOBAL              0 (META)
               LOAD_ATTR                6 (size)
               BINARY_OP               10 (-)
               CALL                     1
               BINARY_OP                0 (+)
               STORE_FAST               1 (meta)

  20           LOAD_FAST_BORROW         1 (meta)
               LOAD_GLOBAL              9 (Node + NULL)
               LOAD_GLOBAL             10 (LEAF)
               BUILD_LIST               0
               CALL                     2
               LOAD_ATTR               13 (encode + NULL|self)
               LOAD_SMALL_INT           1
               CALL                     1
               BUILD_LIST               2
               STORE_FAST               2 (pages)

  21           LOAD_GLOBAL             15 (BPlusTree + NULL)
               LOAD_GLOBAL             17 (SimpleNamespace + NULL)
               LOAD_FAST_BORROW         2 (pages)
               LOAD_ATTR               18 (__getitem__)
               LOAD_CONST               3 (('read',))
               CALL_KW                  1
               LOAD_SMALL_INT           0
               CALL                     2
               STORE_FAST               3 (tree)

  22           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               21 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         3 (tree)
               LOAD_ATTR               23 (_read + NULL|self)
               LOAD_FAST_BORROW         3 (tree)
               LOAD_ATTR               24 (root)
               CALL                     1
               LOAD_GLOBAL              9 (Node + NULL)
               LOAD_GLOBAL             10 (LEAF)
               BUILD_LIST               0
               CALL                     2
               CALL                     2
               POP_TOP

  23           LOAD_GLOBAL              9 (Node + NULL)
               LOAD_GLOBAL             10 (LEAF)
               BUILD_LIST               0
               CALL                     2
               LOAD_ATTR               13 (encode + NULL|self)
               LOAD_SMALL_INT           3
               CALL                     1
               LOAD_FAST_BORROW         2 (pages)
               LOAD_SMALL_INT           1
               STORE_SUBSCR

  24           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               27 (assertRaises + NULL|self)
               LOAD_GLOBAL             28 (ValueError)
               CALL                     1
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     POP_TOP

  25           LOAD_FAST_BORROW         3 (tree)
               LOAD_ATTR               23 (_read + NULL|self)
               LOAD_SMALL_INT           1
               CALL                     1
               POP_TOP

  24   L2:     LOAD_CONST               4 (None)
               LOAD_CONST               4 (None)
               LOAD_CONST               4 (None)
               CALL                     3
               POP_TOP
               LOAD_CONST               4 (None)
               RETURN_VALUE
       L3:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L4)
               NOT_TAKEN
               RERAISE                  2
       L4:     POP_TOP
       L5:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST               4 (None)
               RETURN_VALUE

  --   L6:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [2] lasti
  L3 to L5 -> L6 [4] lasti

Disassembly of <code object TreeTests at 0x7db29d644030, file "tests/test_btree.py", line 28>:
  --           MAKE_CELL                0 (__classdict__)

  28           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('TreeTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          28
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  29           LOAD_CONST               1 (<code object setUp at 0x4c26cf0, file "tests/test_btree.py", line 29>)
               MAKE_FUNCTION
               STORE_NAME               4 (setUp)

  37           LOAD_CONST               2 (<code object test_reopen_by_metadata_id at 0x7db29d70aa30, file "tests/test_btree.py", line 37>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_reopen_by_metadata_id)

  41           LOAD_CONST               3 (<code object test_range_and_duplicate_lookup_cross_leaves at 0x4bf74e0, file "tests/test_btree.py", line 41>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_range_and_duplicate_lookup_cross_leaves)

  51           LOAD_CONST               4 (<code object test_split_repairs_leaf_neighbors at 0x4ca4fb0, file "tests/test_btree.py", line 51>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_split_repairs_leaf_neighbors)

  62           LOAD_CONST               5 (<code object test_insert_across_levels_and_reopen at 0x4c70040, file "tests/test_btree.py", line 62>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_insert_across_levels_and_reopen)

  72           LOAD_CONST               6 (<code object test_reuse_unlinked_nodes_after_reopen at 0x4ca0d00, file "tests/test_btree.py", line 72>)
               MAKE_FUNCTION
               STORE_NAME               9 (test_reuse_unlinked_nodes_after_reopen)

  81           LOAD_CONST               7 (<code object test_merge_and_redistribute_leaf_siblings at 0x4bdd7b0, file "tests/test_btree.py", line 81>)
               MAKE_FUNCTION
               STORE_NAME              10 (test_merge_and_redistribute_leaf_siblings)

  95           LOAD_CONST               8 (<code object test_delete_rebalances_all_levels_and_collapses_root at 0x4bd7ce0, file "tests/test_btree.py", line 95>)
               MAKE_FUNCTION
               STORE_NAME              11 (test_delete_rebalances_all_levels_and_collapses_root)

 109           LOAD_CONST               9 (<code object test_randomized_ranges_against_reference at 0x4d15800, file "tests/test_btree.py", line 109>)
               MAKE_FUNCTION
               STORE_NAME              12 (test_randomized_ranges_against_reference)

 128           LOAD_CONST              10 (<code object check_structure at 0x4ca09d0, file "tests/test_btree.py", line 128>)
               MAKE_FUNCTION
               STORE_NAME              13 (check_structure)
               LOAD_CONST              11 (('pages', 'tree'))
               STORE_NAME              14 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              15 (__classdictcell__)
               LOAD_CONST              12 (None)
               RETURN_VALUE

Disassembly of <code object setUp at 0x4c26cf0, file "tests/test_btree.py", line 29>:
 29           RESUME                   0

 30           LOAD_GLOBAL              1 (TemporaryFile + NULL)
              CALL                     0
              STORE_FAST               1 (file)

 31           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (addCleanup + NULL|self)
              LOAD_FAST_BORROW         1 (file)
              LOAD_ATTR                4 (close)
              CALL                     1
              POP_TOP

 32           LOAD_FAST_BORROW         1 (file)
              LOAD_ATTR                7 (fileno + NULL|self)
              CALL                     0
              STORE_FAST               2 (fd)

 33           LOAD_GLOBAL              9 (SimpleNamespace + NULL)
              LOAD_GLOBAL             11 (partial + NULL)
              LOAD_GLOBAL             12 (allocate_page)
              LOAD_FAST_BORROW         2 (fd)
              CALL                     2

 34           LOAD_GLOBAL             11 (partial + NULL)
              LOAD_GLOBAL             14 (read_page)
              LOAD_FAST_BORROW         2 (fd)
              CALL                     2
              LOAD_GLOBAL             11 (partial + NULL)
              LOAD_GLOBAL             16 (write_page)
              LOAD_FAST_BORROW         2 (fd)
              CALL                     2

 33           LOAD_CONST               0 (('allocate', 'read', 'write'))
              CALL_KW                  3
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR               9 (pages)

 35           LOAD_GLOBAL             20 (BPlusTree)
              LOAD_ATTR               22 (create)
              PUSH_NULL
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               18 (pages)
              LOAD_SMALL_INT           3
              CALL                     2
              LOAD_FAST_BORROW         0 (self)
              STORE_ATTR              12 (tree)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object test_reopen_by_metadata_id at 0x7db29d70aa30, file "tests/test_btree.py", line 37>:
 37           RESUME                   0

 38           LOAD_GLOBAL              1 (BPlusTree + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (pages)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                4 (tree)
              LOAD_ATTR                6 (metadata)
              CALL                     2
              STORE_FAST               1 (tree)

 39           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                9 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         1 (tree)
              LOAD_ATTR               10 (capacity)
              LOAD_FAST_BORROW         1 (tree)
              LOAD_ATTR               13 (_read + NULL|self)
              LOAD_FAST_BORROW         1 (tree)
              LOAD_ATTR               14 (root)
              CALL                     1
              BUILD_TUPLE              2
              LOAD_SMALL_INT           3
              LOAD_GLOBAL             17 (Node + NULL)
              LOAD_GLOBAL             18 (LEAF)
              BUILD_LIST               0
              CALL                     2
              BUILD_TUPLE              2
              CALL                     2
              POP_TOP
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object test_range_and_duplicate_lookup_cross_leaves at 0x4bf74e0, file "tests/test_btree.py", line 41>:
 41           RESUME                   0

 42           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (tree)
              STORE_FAST               1 (t)

 43           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (pages)
              LOAD_ATTR                5 (allocate + NULL|self)
              CALL                     0
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                2 (pages)
              LOAD_ATTR                5 (allocate + NULL|self)
              CALL                     0
              STORE_FAST_STORE_FAST   50 (right, left)

 44           LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                7 (_save + NULL|self)
              LOAD_FAST_BORROW         2 (left)
              LOAD_GLOBAL              9 (Node + NULL)
              LOAD_GLOBAL             10 (LEAF)
              LOAD_CONST               4 ((2, 1))
              LOAD_CONST               5 ((5, 2))
              BUILD_LIST               2
              LOAD_FAST_BORROW         3 (right)
              LOAD_CONST               1 (('next',))
              CALL_KW                  3
              CALL                     2
              POP_TOP

 45           LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                7 (_save + NULL|self)
              LOAD_FAST_BORROW         3 (right)
              LOAD_GLOBAL              9 (Node + NULL)
              LOAD_GLOBAL             10 (LEAF)
              LOAD_CONST               6 ((5, 8))
              LOAD_CONST               7 ((9, 3))
              BUILD_LIST               2
              LOAD_FAST_BORROW         2 (left)
              LOAD_CONST               2 (('prev',))
              CALL_KW                  3
              CALL                     2
              POP_TOP

 46           LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                7 (_save + NULL|self)
              LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR               12 (root)
              LOAD_GLOBAL              9 (Node + NULL)
              LOAD_GLOBAL             14 (BRANCH)
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           1
              LOAD_FAST_BORROW         2 (left)
              BUILD_TUPLE              3
              LOAD_SMALL_INT           5
              LOAD_SMALL_INT           8
              LOAD_FAST_BORROW         3 (right)
              BUILD_TUPLE              3
              BUILD_LIST               2
              CALL                     2
              CALL                     2
              POP_TOP

 47           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               17 (assertEqual + NULL|self)
              LOAD_GLOBAL             19 (list + NULL)
              LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR               21 (scan + NULL|self)
              LOAD_SMALL_INT           3
              LOAD_SMALL_INT           8
              CALL                     2
              CALL                     1
              LOAD_CONST               5 ((5, 2))
              LOAD_CONST               6 ((5, 8))
              BUILD_LIST               2
              CALL                     2
              POP_TOP

 48           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               17 (assertEqual + NULL|self)
              LOAD_GLOBAL             19 (list + NULL)
              LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR               23 (lookup + NULL|self)
              LOAD_SMALL_INT           5
              CALL                     1
              CALL                     1
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           8
              BUILD_LIST               2
              CALL                     2
              POP_TOP

 49           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               17 (assertEqual + NULL|self)
              LOAD_GLOBAL             19 (list + NULL)
              LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR               23 (lookup + NULL|self)
              LOAD_SMALL_INT           1
              CALL                     1
              CALL                     1
              BUILD_LIST               0
              CALL                     2
              POP_TOP
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object test_split_repairs_leaf_neighbors at 0x4ca4fb0, file "tests/test_btree.py", line 51>:
  51           RESUME                   0

  52           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (tree)
               STORE_FAST               1 (t)

  53           LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                3 (_allocate + NULL|self)
               CALL                     0
               STORE_FAST               2 (successor)

  54           LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                5 (_save + NULL|self)
               LOAD_FAST_BORROW         2 (successor)
               LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL              8 (LEAF)
               LOAD_CONST               4 ((8, 0))
               BUILD_LIST               1
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               10 (root)
               LOAD_CONST               1 (('prev',))
               CALL_KW                  3
               CALL                     2
               POP_TOP

  55           LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL              8 (LEAF)
               LOAD_GLOBAL             13 (range + NULL)
               LOAD_SMALL_INT           4
               CALL                     1
               GET_ITER
               LOAD_FAST_AND_CLEAR      3 (i)
               SWAP                     2
       L1:     BUILD_LIST               0
               SWAP                     2
       L2:     FOR_ITER                 6 (to L3)
               STORE_FAST_LOAD_FAST    51 (i, i)
               LOAD_SMALL_INT           0
               BUILD_TUPLE              2
               LIST_APPEND              2
               JUMP_BACKWARD            8 (to L2)
       L3:     END_FOR
               POP_ITER
       L4:     SWAP                     2
               STORE_FAST               3 (i)
               LOAD_FAST_BORROW         2 (successor)
               LOAD_CONST               2 (('next',))
               CALL_KW                  3
               STORE_FAST               4 (too_many)

  56           LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               15 (_split + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               10 (root)
               LOAD_FAST_BORROW         4 (too_many)
               CALL                     2
               UNPACK_SEQUENCE          3
               STORE_FAST_STORE_FAST   86 (key, rid)
               STORE_FAST               7 (middle)

  57           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (key, rid)
               BUILD_TUPLE              2
               LOAD_CONST               5 ((2, 0))
               CALL                     2
               POP_TOP

  58           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               19 (_read + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               10 (root)
               CALL                     1
               LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL              8 (LEAF)
               LOAD_CONST               6 ((0, 0))
               LOAD_CONST               7 ((1, 0))
               BUILD_LIST               2
               LOAD_FAST_BORROW         7 (middle)
               LOAD_CONST               2 (('next',))
               CALL_KW                  3
               CALL                     2
               POP_TOP

  59           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               19 (_read + NULL|self)
               LOAD_FAST_BORROW         7 (middle)
               CALL                     1
               LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL              8 (LEAF)
               LOAD_CONST               5 ((2, 0))
               LOAD_CONST               8 ((3, 0))
               BUILD_LIST               2
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               10 (root)
               LOAD_FAST_BORROW         2 (successor)
               CALL                     4
               CALL                     2
               POP_TOP

  60           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               19 (_read + NULL|self)
               LOAD_FAST_BORROW         2 (successor)
               CALL                     1
               LOAD_ATTR               20 (prev)
               LOAD_FAST_BORROW         7 (middle)
               CALL                     2
               POP_TOP
               LOAD_CONST               3 (None)
               RETURN_VALUE

  --   L5:     SWAP                     2
               POP_TOP

  55           SWAP                     2
               STORE_FAST               3 (i)
               RERAISE                  0
ExceptionTable:
  L1 to L4 -> L5 [5]

Disassembly of <code object test_insert_across_levels_and_reopen at 0x4c70040, file "tests/test_btree.py", line 62>:
  62           RESUME                   0

  63           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (tree)
               STORE_FAST               1 (t)

  64           LOAD_GLOBAL              3 (reversed + NULL)
               LOAD_GLOBAL              5 (range + NULL)
               LOAD_SMALL_INT          50
               CALL                     1
               CALL                     1
               GET_ITER
               LOAD_FAST_AND_CLEAR      2 (i)
               SWAP                     2
       L1:     BUILD_LIST               0
               SWAP                     2
       L2:     FOR_ITER                13 (to L3)
               STORE_FAST_LOAD_FAST    34 (i, i)
               LOAD_SMALL_INT           5
               BINARY_OP                6 (%)
               LOAD_FAST_BORROW         2 (i)
               BUILD_TUPLE              2
               LIST_APPEND              2
               JUMP_BACKWARD           15 (to L2)
       L3:     END_FOR
               POP_ITER
       L4:     STORE_FAST               3 (pairs)
               STORE_FAST               2 (i)

  65           LOAD_FAST_BORROW         3 (pairs)
               GET_ITER
       L5:     FOR_ITER                34 (to L6)
               STORE_FAST               4 (pair)

  66           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                7 (assertTrue + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                8 (insert)
               PUSH_NULL
               LOAD_FAST_BORROW         4 (pair)
               PUSH_NULL
               CALL_FUNCTION_EX
               CALL                     1
               POP_TOP
               JUMP_BACKWARD           36 (to L5)

  65   L6:     END_FOR
               POP_ITER

  67           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               11 (assertFalse + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                8 (insert)
               PUSH_NULL
               LOAD_FAST_BORROW         3 (pairs)
               LOAD_CONST               3 (-1)
               BINARY_OP               26 ([])
               PUSH_NULL
               CALL_FUNCTION_EX
               CALL                     1
               POP_TOP

  68           LOAD_GLOBAL             13 (BPlusTree + NULL)
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               14 (pages)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               16 (metadata)
               CALL                     2
               STORE_FAST               5 (reopened)

  69           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               19 (assertEqual + NULL|self)
               LOAD_GLOBAL             21 (list + NULL)
               LOAD_FAST_BORROW         5 (reopened)
               LOAD_ATTR               23 (scan + NULL|self)
               LOAD_SMALL_INT           0
               LOAD_SMALL_INT           4
               CALL                     2
               CALL                     1
               LOAD_GLOBAL             25 (sorted + NULL)
               LOAD_FAST_BORROW         3 (pairs)
               CALL                     1
               CALL                     2
               POP_TOP

  70           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               19 (assertEqual + NULL|self)
               LOAD_GLOBAL             21 (list + NULL)
               LOAD_FAST_BORROW         5 (reopened)
               LOAD_ATTR               27 (lookup + NULL|self)
               LOAD_SMALL_INT           3
               CALL                     1
               CALL                     1
               LOAD_GLOBAL             25 (sorted + NULL)
               LOAD_CONST               1 (<code object <genexpr> at 0x7db29d736bc0, file "tests/test_btree.py", line 70>)
               MAKE_FUNCTION
               LOAD_FAST_BORROW         3 (pairs)
               GET_ITER
               CALL                     0
               CALL                     1
               CALL                     2
               POP_TOP
               LOAD_CONST               2 (None)
               RETURN_VALUE

  --   L7:     SWAP                     2
               POP_TOP

  64           SWAP                     2
               STORE_FAST               2 (i)
               RERAISE                  0
ExceptionTable:
  L1 to L4 -> L7 [2]

Disassembly of <code object <genexpr> at 0x7db29d736bc0, file "tests/test_btree.py", line 70>:
  70           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                18 (to L5)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   18 (k, r)
               LOAD_FAST_BORROW         1 (k)
               LOAD_SMALL_INT           3
               COMPARE_OP              88 (bool(==))
       L3:     POP_JUMP_IF_TRUE         3 (to L4)
               NOT_TAKEN
               JUMP_BACKWARD           14 (to L2)
       L4:     LOAD_FAST_BORROW         2 (r)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           20 (to L2)
       L5:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L6:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L3 -> L6 [0] lasti
  L4 to L6 -> L6 [0] lasti

Disassembly of <code object test_reuse_unlinked_nodes_after_reopen at 0x4ca0d00, file "tests/test_btree.py", line 72>:
 72           RESUME                   0

 73           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                0 (tree)
              STORE_FAST               1 (t)

 74           LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                3 (_allocate + NULL|self)
              CALL                     0
              LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                3 (_allocate + NULL|self)
              CALL                     0
              STORE_FAST_STORE_FAST   50 (second, first)

 75           LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                5 (_release + NULL|self)
              LOAD_FAST_BORROW         2 (first)
              CALL                     1
              POP_TOP

 76           LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR                5 (_release + NULL|self)
              LOAD_FAST_BORROW         3 (second)
              CALL                     1
              POP_TOP

 77           LOAD_GLOBAL              7 (BPlusTree + NULL)
              LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                8 (pages)
              LOAD_FAST_BORROW         1 (t)
              LOAD_ATTR               10 (metadata)
              CALL                     2
              STORE_FAST               4 (opened)

 78           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               13 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         4 (opened)
              LOAD_ATTR                3 (_allocate + NULL|self)
              CALL                     0
              LOAD_FAST_BORROW         4 (opened)
              LOAD_ATTR                3 (_allocate + NULL|self)
              CALL                     0
              BUILD_LIST               2
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (second, first)
              BUILD_LIST               2
              CALL                     2
              POP_TOP

 79           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               13 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         4 (opened)
              LOAD_ATTR               14 (free)
              LOAD_SMALL_INT           0
              CALL                     2
              POP_TOP
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object test_merge_and_redistribute_leaf_siblings at 0x4bdd7b0, file "tests/test_btree.py", line 81>:
  81           RESUME                   0

  82           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (tree)
               STORE_FAST               1 (t)

  83           LOAD_CONST               4 ((2, 3))
               GET_ITER
       L1:     EXTENDED_ARG             1
               FOR_ITER               328 (to L7)
               STORE_FAST               2 (n)

  84           LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                3 (_allocate + NULL|self)
               CALL                     0
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                3 (_allocate + NULL|self)
               CALL                     0
               STORE_FAST_STORE_FAST   67 (right, left)

  85           LOAD_FAST                1 (t)
               LOAD_ATTR                5 (_save + NULL|self)
               LOAD_FAST                4 (right)
               LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL              8 (LEAF)
               LOAD_GLOBAL             11 (range + NULL)
               LOAD_SMALL_INT           2
               LOAD_FAST_BORROW         2 (n)
               LOAD_SMALL_INT           2
               BINARY_OP                0 (+)
               CALL                     2
               GET_ITER
               LOAD_FAST_AND_CLEAR      5 (i)
               SWAP                     2
       L2:     BUILD_LIST               0
               SWAP                     2
       L3:     FOR_ITER                 6 (to L4)
               STORE_FAST_LOAD_FAST    85 (i, i)
               LOAD_SMALL_INT           0
               BUILD_TUPLE              2
               LIST_APPEND              2
               JUMP_BACKWARD            8 (to L3)
       L4:     END_FOR
               POP_ITER
       L5:     SWAP                     2
               STORE_FAST               5 (i)
               LOAD_FAST_BORROW         3 (left)
               LOAD_CONST               1 (('prev',))
               CALL_KW                  3
               CALL                     2
               POP_TOP

  86           LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL             12 (BRANCH)
               LOAD_SMALL_INT           0
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         3 (left)
               BUILD_TUPLE              3
               LOAD_SMALL_INT           2
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         4 (right)
               BUILD_TUPLE              3
               BUILD_LIST               2
               CALL                     2
               STORE_FAST               6 (parent)

  87           LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               15 (_rebalance + NULL|self)
               LOAD_FAST_BORROW         6 (parent)
               LOAD_SMALL_INT           0
               LOAD_GLOBAL              7 (Node + NULL)
               LOAD_GLOBAL              8 (LEAF)
               LOAD_CONST               5 ((0, 0))
               BUILD_LIST               1
               LOAD_FAST_BORROW         4 (right)
               LOAD_CONST               2 (('next',))
               CALL_KW                  3
               CALL                     3
               POP_TOP

  88           LOAD_FAST_BORROW         2 (n)
               LOAD_SMALL_INT           2
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE       78 (to L6)
               NOT_TAKEN

  89           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         6 (parent)
               LOAD_ATTR               18 (items)
               LOAD_SMALL_INT           0
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         3 (left)
               BUILD_TUPLE              3
               BUILD_LIST               1
               CALL                     2
               POP_TOP

  90           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               21 (_read + NULL|self)
               LOAD_FAST_BORROW         3 (left)
               CALL                     1
               LOAD_ATTR               22 (next)
               LOAD_SMALL_INT           0
               CALL                     2
               POP_TOP
               JUMP_BACKWARD          247 (to L1)

  92   L6:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         6 (parent)
               LOAD_ATTR               18 (items)
               LOAD_SMALL_INT           0
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         3 (left)
               BUILD_TUPLE              3
               LOAD_SMALL_INT           3
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         4 (right)
               BUILD_TUPLE              3
               BUILD_LIST               2
               CALL                     2
               POP_TOP

  93           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               21 (_read + NULL|self)
               LOAD_FAST_BORROW         4 (right)
               CALL                     1
               LOAD_ATTR               18 (items)
               LOAD_CONST               6 ((3, 0))
               LOAD_CONST               7 ((4, 0))
               BUILD_LIST               2
               CALL                     2
               POP_TOP
               EXTENDED_ARG             1
               JUMP_BACKWARD          331 (to L1)

  83   L7:     END_FOR
               POP_ITER
               LOAD_CONST               3 (None)
               RETURN_VALUE

  --   L8:     SWAP                     2
               POP_TOP

  85           SWAP                     2
               STORE_FAST               5 (i)
               RERAISE                  0
ExceptionTable:
  L2 to L5 -> L8 [9]

Disassembly of <code object test_delete_rebalances_all_levels_and_collapses_root at 0x4bd7ce0, file "tests/test_btree.py", line 95>:
  95           RESUME                   0

  96           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                0 (tree)
               STORE_FAST               1 (t)

  97           LOAD_GLOBAL              3 (range + NULL)
               LOAD_SMALL_INT          79
               CALL                     1
               GET_ITER
               LOAD_FAST_AND_CLEAR      2 (i)
               SWAP                     2
       L1:     BUILD_SET                0
               SWAP                     2
       L2:     FOR_ITER                20 (to L3)
               STORE_FAST_LOAD_FAST    34 (i, i)
               LOAD_SMALL_INT           7
               BINARY_OP                6 (%)
               LOAD_SMALL_INT           3
               BINARY_OP               10 (-)
               LOAD_FAST_BORROW         2 (i)
               BUILD_TUPLE              2
               SET_ADD                  2
               JUMP_BACKWARD           22 (to L2)
       L3:     END_FOR
               POP_ITER
       L4:     STORE_FAST               3 (remaining)
               STORE_FAST               2 (i)

  98           LOAD_GLOBAL              5 (sorted + NULL)
               LOAD_FAST_BORROW         3 (remaining)
               CALL                     1
               GET_ITER
       L5:     FOR_ITER                19 (to L6)
               STORE_FAST               4 (pair)

  99           LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR                6 (insert)
               PUSH_NULL
               LOAD_FAST_BORROW         4 (pair)
               PUSH_NULL
               CALL_FUNCTION_EX
               POP_TOP
               JUMP_BACKWARD           21 (to L5)

  98   L6:     END_FOR
               POP_ITER

 100           LOAD_GLOBAL              5 (sorted + NULL)
               LOAD_FAST_BORROW         3 (remaining)
               LOAD_CONST               1 (<code object <lambda> at 0x7db29d621590, file "tests/test_btree.py", line 100>)
               MAKE_FUNCTION
               LOAD_CONST               2 (('key',))
               CALL_KW                  2
               GET_ITER
       L7:     FOR_ITER               134 (to L8)
               STORE_FAST               4 (pair)

 101           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                9 (assertTrue + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               10 (delete)
               PUSH_NULL
               LOAD_FAST_BORROW         4 (pair)
               PUSH_NULL
               CALL_FUNCTION_EX
               CALL                     1
               POP_TOP

 102           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               13 (assertFalse + NULL|self)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               10 (delete)
               PUSH_NULL
               LOAD_FAST_BORROW         4 (pair)
               PUSH_NULL
               CALL_FUNCTION_EX
               CALL                     1
               POP_TOP

 103           LOAD_FAST_BORROW         3 (remaining)
               LOAD_ATTR               15 (remove + NULL|self)
               LOAD_FAST_BORROW         4 (pair)
               CALL                     1
               POP_TOP

 104           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_GLOBAL             19 (list + NULL)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               21 (scan + NULL|self)
               LOAD_CONST               4 (-3)
               LOAD_SMALL_INT           3
               CALL                     2
               CALL                     1
               LOAD_GLOBAL              5 (sorted + NULL)
               LOAD_FAST_BORROW         3 (remaining)
               CALL                     1
               CALL                     2
               POP_TOP
               JUMP_BACKWARD          136 (to L7)

 100   L8:     END_FOR
               POP_ITER

 105           LOAD_GLOBAL             23 (BPlusTree + NULL)
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               24 (pages)
               LOAD_FAST_BORROW         1 (t)
               LOAD_ATTR               26 (metadata)
               CALL                     2
               STORE_FAST               5 (opened)

 106           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         5 (opened)
               LOAD_ATTR               29 (_read + NULL|self)
               LOAD_FAST_BORROW         5 (opened)
               LOAD_ATTR               30 (root)
               CALL                     1
               LOAD_GLOBAL             33 (Node + NULL)
               LOAD_GLOBAL             34 (LEAF)
               BUILD_LIST               0
               CALL                     2
               CALL                     2
               POP_TOP

 107           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                9 (assertTrue + NULL|self)
               LOAD_FAST_BORROW         5 (opened)
               LOAD_ATTR                7 (insert + NULL|self)
               LOAD_CONST               5 (-1)
               LOAD_SMALL_INT           9
               CALL                     2
               CALL                     1
               POP_TOP
               LOAD_CONST               3 (None)
               RETURN_VALUE

  --   L9:     SWAP                     2
               POP_TOP

  97           SWAP                     2
               STORE_FAST               2 (i)
               RERAISE                  0
ExceptionTable:
  L1 to L4 -> L9 [2]

Disassembly of <code object <lambda> at 0x7db29d621590, file "tests/test_btree.py", line 100>:
100           RESUME                   0
              LOAD_FAST_BORROW         0 (p)
              LOAD_SMALL_INT           1
              BINARY_OP               26 ([])
              LOAD_SMALL_INT           5
              BINARY_OP                6 (%)
              LOAD_FAST_BORROW         0 (p)
              LOAD_SMALL_INT           0
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         0 (p)
              LOAD_SMALL_INT           1
              BINARY_OP               26 ([])
              UNARY_NEGATIVE
              BUILD_TUPLE              3
              RETURN_VALUE

Disassembly of <code object test_randomized_ranges_against_reference at 0x4d15800, file "tests/test_btree.py", line 109>:
  --           MAKE_CELL                8 (high)
               MAKE_CELL                9 (low)

 109           RESUME                   0

 110           LOAD_SMALL_INT           0
               LOAD_CONST               1 (('Random',))
               IMPORT_NAME              0 (random)
               IMPORT_FROM              1 (Random)
               STORE_FAST               1 (Random)
               POP_TOP

 111           LOAD_FAST_BORROW         1 (Random)
               PUSH_NULL
               LOAD_CONST               2 (513)
               CALL                     1
               STORE_FAST               2 (rng)

 112           LOAD_CONST               7 ((3, 4, 5))
               GET_ITER
       L1:     EXTENDED_ARG             1
               FOR_ITER               409 (to L6)
               STORE_FAST               3 (fanout)

 113           LOAD_GLOBAL              4 (BPlusTree)
               LOAD_ATTR                6 (create)
               PUSH_NULL
               LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                8 (pages)
               LOAD_FAST_BORROW         3 (fanout)
               CALL                     2
               STORE_FAST               4 (t)

 114           LOAD_GLOBAL             11 (set + NULL)
               CALL                     0
               STORE_FAST               5 (expected)

 115           LOAD_GLOBAL             13 (range + NULL)
               LOAD_CONST               3 (300)
               CALL                     1
               GET_ITER
       L2:     EXTENDED_ARG             1
               FOR_ITER               329 (to L5)
               STORE_FAST               6 (_)

 116           LOAD_FAST_BORROW         2 (rng)
               LOAD_ATTR               15 (randrange + NULL|self)
               LOAD_CONST               8 (-7)
               LOAD_SMALL_INT           8
               CALL                     2
               LOAD_FAST_BORROW         2 (rng)
               LOAD_ATTR               15 (randrange + NULL|self)
               LOAD_SMALL_INT          13
               CALL                     1
               BUILD_TUPLE              2
               STORE_FAST               7 (pair)

 117           LOAD_FAST_BORROW         2 (rng)
               LOAD_ATTR               17 (getrandbits + NULL|self)
               LOAD_SMALL_INT           1
               CALL                     1
               TO_BOOL
               POP_JUMP_IF_FALSE       53 (to L3)
               NOT_TAKEN

 118           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               19 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         4 (t)
               LOAD_ATTR               20 (insert)
               PUSH_NULL
               LOAD_FAST_BORROW         7 (pair)
               PUSH_NULL
               CALL_FUNCTION_EX
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 117 (pair, expected)
               CONTAINS_OP              1 (not in)
               CALL                     2
               POP_TOP

 119           LOAD_FAST_BORROW         5 (expected)
               LOAD_ATTR               23 (add + NULL|self)
               LOAD_FAST_BORROW         7 (pair)
               CALL                     1
               POP_TOP
               JUMP_FORWARD            51 (to L4)

 121   L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               19 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         4 (t)
               LOAD_ATTR               24 (delete)
               PUSH_NULL
               LOAD_FAST_BORROW         7 (pair)
               PUSH_NULL
               CALL_FUNCTION_EX
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 117 (pair, expected)
               CONTAINS_OP              0 (in)
               CALL                     2
               POP_TOP

 122           LOAD_FAST_BORROW         5 (expected)
               LOAD_ATTR               27 (discard + NULL|self)
               LOAD_FAST_BORROW         7 (pair)
               CALL                     1
               POP_TOP

 123   L4:     LOAD_GLOBAL             29 (sorted + NULL)
               LOAD_FAST_BORROW         2 (rng)
               LOAD_ATTR               31 (sample + NULL|self)
               LOAD_GLOBAL             13 (range + NULL)
               LOAD_CONST               9 (-8)
               LOAD_SMALL_INT           9
               CALL                     2
               LOAD_SMALL_INT           2
               CALL                     2
               CALL                     1
               UNPACK_SEQUENCE          2
               STORE_DEREF              9 (low)
               STORE_DEREF              8 (high)

 124           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               19 (assertEqual + NULL|self)
               LOAD_GLOBAL             33 (list + NULL)
               LOAD_FAST_BORROW         4 (t)
               LOAD_ATTR               35 (scan + NULL|self)
               LOAD_DEREF               9 (low)
               LOAD_DEREF               8 (high)
               CALL                     2
               CALL                     1
               LOAD_GLOBAL             29 (sorted + NULL)
               LOAD_FAST_BORROW         8 (high)
               LOAD_FAST_BORROW         9 (low)
               BUILD_TUPLE              2
               LOAD_CONST               4 (<code object <genexpr> at 0x7db29d645a50, file "tests/test_btree.py", line 124>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               LOAD_FAST_BORROW         5 (expected)
               GET_ITER
               CALL                     0
               CALL                     1
               CALL                     2
               POP_TOP

 125           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               19 (assertEqual + NULL|self)
               LOAD_GLOBAL             33 (list + NULL)
               LOAD_FAST_BORROW         4 (t)
               LOAD_ATTR               37 (lookup + NULL|self)
               LOAD_DEREF               9 (low)
               CALL                     1
               CALL                     1
               LOAD_GLOBAL             29 (sorted + NULL)
               LOAD_FAST_BORROW         9 (low)
               BUILD_TUPLE              1
               LOAD_CONST               5 (<code object <genexpr> at 0x7db29d7b7cc0, file "tests/test_btree.py", line 125>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               LOAD_FAST_BORROW         5 (expected)
               GET_ITER
               CALL                     0
               CALL                     1
               CALL                     2
               POP_TOP
               EXTENDED_ARG             1
               JUMP_BACKWARD          332 (to L2)

 115   L5:     END_FOR
               POP_ITER

 126           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               39 (check_structure + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 69 (t, expected)
               CALL                     2
               POP_TOP
               EXTENDED_ARG             1
               JUMP_BACKWARD          412 (to L1)

 112   L6:     END_FOR
               POP_ITER
               LOAD_CONST               6 (None)
               RETURN_VALUE

Disassembly of <code object <genexpr> at 0x7db29d645a50, file "tests/test_btree.py", line 124>:
  --           COPY_FREE_VARS           2

 124           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                35 (to L8)
               STORE_FAST               1 (p)
               LOAD_DEREF               3 (low)
               LOAD_FAST_BORROW         1 (p)
               LOAD_SMALL_INT           0
               BINARY_OP               26 ([])
               SWAP                     2
               COPY                     2
               COMPARE_OP              58 (bool(<=))
               POP_JUMP_IF_FALSE       10 (to L5)
               NOT_TAKEN
               LOAD_DEREF               2 (high)
               COMPARE_OP              58 (bool(<=))
       L3:     POP_JUMP_IF_TRUE         3 (to L4)
               NOT_TAKEN
               JUMP_BACKWARD           27 (to L2)
       L4:     JUMP_FORWARD             3 (to L7)
       L5:     POP_TOP
       L6:     JUMP_BACKWARD           31 (to L2)
       L7:     LOAD_FAST_BORROW         1 (p)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           37 (to L2)
       L8:     END_FOR
               POP_ITER
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L9:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L3 -> L9 [0] lasti
  L4 to L6 -> L9 [0] lasti
  L7 to L9 -> L9 [0] lasti

Disassembly of <code object <genexpr> at 0x7db29d7b7cc0, file "tests/test_btree.py", line 125>:
  --           COPY_FREE_VARS           1

 125           RETURN_GENERATOR
               POP_TOP
       L1:     RESUME                   0
               LOAD_FAST                0 (.0)
       L2:     FOR_ITER                18 (to L5)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   18 (k, r)
               LOAD_FAST_BORROW         1 (k)
               LOAD_DEREF               3 (low)
               COMPARE_OP              88 (bool(==))
       L3:     POP_JUMP_IF_TRUE         3 (to L4)
               NOT_TAKEN
               JUMP_BACKWARD           14 (to L2)
       L4:     LOAD_FAST_BORROW         2 (r)
               YIELD_VALUE              0
               RESUME                   5
               POP_TOP
               JUMP_BACKWARD           20 (to L2)
       L5:     END_FOR
               POP_ITER
               LOAD_CONST               0 (None)
               RETURN_VALUE

  --   L6:     CALL_INTRINSIC_1         3 (INTRINSIC_STOPITERATION_ERROR)
               RERAISE                  1
ExceptionTable:
  L1 to L3 -> L6 [0] lasti
  L4 to L6 -> L6 [0] lasti

Disassembly of <code object check_structure at 0x4ca09d0, file "tests/test_btree.py", line 128>:
  --            MAKE_CELL                0 (self)
                MAKE_CELL                1 (t)
                MAKE_CELL                9 (depths)
                MAKE_CELL               10 (leaves)
                MAKE_CELL               11 (seen)
                MAKE_CELL               12 (visit)

 128            RESUME                   0

 129            BUILD_LIST               0
                LOAD_GLOBAL              1 (set + NULL)
                CALL                     0
                LOAD_GLOBAL              1 (set + NULL)
                CALL                     0
                SWAP                     3
                STORE_DEREF             10 (leaves)
                STORE_DEREF              9 (depths)
                STORE_DEREF             11 (seen)

 130            LOAD_FAST_BORROW         9 (depths)
                LOAD_FAST_BORROW        10 (leaves)
                LOAD_FAST_BORROW        11 (seen)
                LOAD_FAST_BORROW         0 (self)
                LOAD_FAST_BORROW         1 (t)
                LOAD_FAST_BORROW        12 (visit)
                BUILD_TUPLE              6
                LOAD_CONST               0 (<code object visit at 0x4b49a80, file "tests/test_btree.py", line 130>)
                MAKE_FUNCTION
                SET_FUNCTION_ATTRIBUTE   8 (closure)
                STORE_DEREF             12 (visit)

 143            LOAD_DEREF              12 (visit)
                PUSH_NULL
                LOAD_DEREF               1 (t)
                LOAD_ATTR                2 (root)
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

 144            LOAD_DEREF               0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (len + NULL)
                LOAD_DEREF               9 (depths)
                CALL                     1
                LOAD_SMALL_INT           1
                CALL                     2
                POP_TOP

 145            LOAD_SMALL_INT           0
                BUILD_LIST               1
                LOAD_DEREF              10 (leaves)
                GET_ITER
                LOAD_FAST_AND_CLEAR      3 (page_id)
                LOAD_FAST_AND_CLEAR      4 (_)
                SWAP                     3
        L1:     BUILD_LIST               0
                SWAP                     2
        L2:     FOR_ITER                 7 (to L3)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   52 (page_id, _)
                LOAD_FAST_BORROW         3 (page_id)
                LIST_APPEND              2
                JUMP_BACKWARD            9 (to L2)
        L3:     END_FOR
                POP_ITER
        L4:     SWAP                     3
                STORE_FAST               4 (_)
                STORE_FAST               3 (page_id)
                BINARY_OP                0 (+)
                LOAD_SMALL_INT           0
                BUILD_LIST               1
                BINARY_OP                0 (+)
                STORE_FAST               5 (ids)

 146            LOAD_GLOBAL              9 (enumerate + NULL)
                LOAD_DEREF              10 (leaves)
                LOAD_SMALL_INT           1
                CALL                     2
                GET_ITER
        L5:     FOR_ITER                76 (to L6)
                UNPACK_SEQUENCE          2
                STORE_FAST               6 (i)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   71 (_, leaf)

 147            LOAD_DEREF               0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         7 (leaf)
                LOAD_ATTR               10 (prev)
                LOAD_FAST_BORROW         7 (leaf)
                LOAD_ATTR               12 (next)
                BUILD_TUPLE              2
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (ids, i)
                LOAD_SMALL_INT           1
                BINARY_OP               10 (-)
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (ids, i)
                LOAD_SMALL_INT           1
                BINARY_OP                0 (+)
                BINARY_OP               26 ([])
                BUILD_TUPLE              2
                CALL                     2
                POP_TOP
                JUMP_BACKWARD           78 (to L5)

 146    L6:     END_FOR
                POP_ITER

 148            LOAD_DEREF               0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_DEREF              10 (leaves)
                GET_ITER
                LOAD_FAST_AND_CLEAR      4 (_)
                LOAD_FAST_AND_CLEAR      7 (leaf)
                LOAD_FAST_AND_CLEAR      8 (pair)
                SWAP                     4
        L7:     BUILD_LIST               0
                SWAP                     2
        L8:     FOR_ITER                25 (to L11)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   71 (_, leaf)
                LOAD_FAST_BORROW         7 (leaf)
                LOAD_ATTR               14 (items)
                GET_ITER
        L9:     FOR_ITER                 4 (to L10)
                STORE_FAST_LOAD_FAST   136 (pair, pair)
                LIST_APPEND              3
                JUMP_BACKWARD            6 (to L9)
       L10:     END_FOR
                POP_ITER
                JUMP_BACKWARD           27 (to L8)
       L11:     END_FOR
                POP_ITER
       L12:     SWAP                     4
                STORE_FAST               8 (pair)
                STORE_FAST               7 (leaf)
                STORE_FAST               4 (_)
                LOAD_GLOBAL             17 (sorted + NULL)
                LOAD_FAST_BORROW         2 (expected)
                CALL                     1
                CALL                     2
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L13:     SWAP                     2
                POP_TOP

 145            SWAP                     3
                STORE_FAST               4 (_)
                STORE_FAST               3 (page_id)
                RERAISE                  0

  --   L14:     SWAP                     2
                POP_TOP

 148            SWAP                     4
                STORE_FAST               8 (pair)
                STORE_FAST               7 (leaf)
                STORE_FAST               4 (_)
                RERAISE                  0
ExceptionTable:
  L1 to L4 -> L13 [4]
  L7 to L12 -> L14 [6]

Disassembly of <code object visit at 0x4b49a80, file "tests/test_btree.py", line 130>:
  --           COPY_FREE_VARS           6

 130           RESUME                   0

 131           LOAD_DEREF               9 (self)
               LOAD_ATTR                1 (assertNotIn + NULL|self)
               LOAD_FAST_BORROW         0 (page_id)
               LOAD_DEREF               8 (seen)
               CALL                     2
               POP_TOP

 132           LOAD_DEREF               8 (seen)
               LOAD_ATTR                3 (add + NULL|self)
               LOAD_FAST_BORROW         0 (page_id)
               CALL                     1
               POP_TOP

 133           LOAD_DEREF              10 (t)
               LOAD_ATTR                5 (_read + NULL|self)
               LOAD_FAST_BORROW         0 (page_id)
               CALL                     1
               STORE_FAST               2 (node)

 134           LOAD_FAST_BORROW         0 (page_id)
               LOAD_DEREF              10 (t)
               LOAD_ATTR                6 (root)
               COMPARE_OP             119 (bool(!=))
               POP_JUMP_IF_FALSE       62 (to L1)
               NOT_TAKEN

 135           LOAD_DEREF               9 (self)
               LOAD_ATTR                9 (assertGreaterEqual + NULL|self)
               LOAD_GLOBAL             11 (len + NULL)
               LOAD_FAST_BORROW         2 (node)
               LOAD_ATTR               12 (items)
               CALL                     1
               LOAD_DEREF              10 (t)
               LOAD_ATTR               14 (capacity)
               LOAD_SMALL_INT           1
               BINARY_OP                0 (+)
               LOAD_SMALL_INT           2
               BINARY_OP                2 (//)
               CALL                     2
               POP_TOP

 136   L1:     LOAD_FAST_BORROW         2 (node)
               LOAD_ATTR               16 (kind)
               LOAD_GLOBAL             18 (LEAF)
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE       37 (to L2)
               NOT_TAKEN

 137           LOAD_DEREF               7 (leaves)
               LOAD_ATTR               21 (append + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 2 (page_id, node)
               BUILD_TUPLE              2
               CALL                     1
               POP_TOP

 138           LOAD_DEREF               6 (depths)
               LOAD_ATTR                3 (add + NULL|self)
               LOAD_FAST_BORROW         1 (depth)
               CALL                     1
               POP_TOP
               JUMP_FORWARD            54 (to L5)

 140   L2:     LOAD_FAST_BORROW         2 (node)
               LOAD_ATTR               12 (items)
               GET_ITER
       L3:     FOR_ITER                38 (to L4)
               UNPACK_SEQUENCE          3
               STORE_FAST_STORE_FAST   52 (key, rid)
               STORE_FAST               5 (child_id)

 141           LOAD_DEREF               9 (self)
               LOAD_ATTR               23 (assertEqual + NULL|self)
               LOAD_DEREF              11 (visit)
               PUSH_NULL
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 81 (child_id, depth)
               LOAD_SMALL_INT           1
               BINARY_OP                0 (+)
               CALL                     2
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 52 (key, rid)
               BUILD_TUPLE              2
               CALL                     2
               POP_TOP
               JUMP_BACKWARD           40 (to L3)

 140   L4:     END_FOR
               POP_ITER

 142   L5:     LOAD_FAST_BORROW         2 (node)
               LOAD_ATTR               12 (items)
               TO_BOOL
               POP_JUMP_IF_FALSE       27 (to L6)
               NOT_TAKEN
               LOAD_FAST_BORROW         2 (node)
               LOAD_ATTR               12 (items)
               LOAD_SMALL_INT           0
               BINARY_OP               26 ([])
               LOAD_CONST               1 (slice(None, 2, None))
               BINARY_OP               26 ([])
               RETURN_VALUE
       L6:     LOAD_CONST               2 (None)
               RETURN_VALUE

```

### tests/test_cli.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Path',))
              IMPORT_NAME              0 (pathlib)
              IMPORT_FROM              1 (Path)
              STORE_NAME               1 (Path)
              POP_TOP

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              2 (subprocess)
              STORE_NAME               2 (subprocess)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              3 (sys)
              STORE_NAME               3 (sys)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('TemporaryDirectory',))
              IMPORT_NAME              4 (tempfile)
              IMPORT_FROM              5 (TemporaryDirectory)
              STORE_NAME               5 (TemporaryDirectory)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               2 (None)
              IMPORT_NAME              6 (unittest)
              STORE_NAME               6 (unittest)

  8           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               4 (<code object CliTests at 0x7db29e04ed30, file "tests/test_cli.py", line 8>)
              MAKE_FUNCTION
              LOAD_CONST               5 ('CliTests')
              LOAD_NAME                6 (unittest)
              LOAD_ATTR               14 (TestCase)
              CALL                     3
              STORE_NAME               8 (CliTests)
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object CliTests at 0x7db29e04ed30, file "tests/test_cli.py", line 8>:
  --           MAKE_CELL                0 (__classdict__)

   8           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('CliTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           8
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

   9           LOAD_CONST               1 (<code object test_insert_then_scan_in_separate_processes at 0x4b9f2b0, file "tests/test_cli.py", line 9>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_insert_then_scan_in_separate_processes)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_insert_then_scan_in_separate_processes at 0x4b9f2b0, file "tests/test_cli.py", line 9>:
   9           RESUME                   0

  10           LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
               CALL                     0
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     STORE_FAST               1 (directory)

  11           LOAD_GLOBAL              3 (Path + NULL)
               LOAD_FAST_BORROW         1 (directory)
               CALL                     1
               LOAD_CONST               0 ('data')
               BINARY_OP               11 (/)
               STORE_FAST               2 (path)

  12           LOAD_GLOBAL              4 (sys)
               LOAD_ATTR                6 (executable)
               LOAD_CONST               1 ('-m')
               LOAD_CONST               2 ('pydb_vm')
               BUILD_LIST               3
               STORE_FAST               3 (argv)

  13           LOAD_CONST               3 (b'00ff0a\n\n')
               LOAD_CONST               4 (b'ab')
               LOAD_CONST               5 (4076)
               BINARY_OP                5 (*)
               BINARY_OP                0 (+)
               LOAD_CONST               6 (b'\n')
               BINARY_OP                0 (+)
               STORE_FAST               4 (rows)

  14           LOAD_GLOBAL              8 (subprocess)
               LOAD_ATTR               10 (run)
               PUSH_NULL
               BUILD_LIST               0
               LOAD_FAST_BORROW         3 (argv)
               LIST_EXTEND              1
               LOAD_CONST               7 ('insert')
               LIST_APPEND              1
               LOAD_FAST_BORROW         2 (path)
               LIST_APPEND              1
               LOAD_FAST_BORROW         4 (rows)
               LOAD_CONST               8 (True)
               LOAD_CONST               9 (('input', 'check'))
               CALL_KW                  3
               POP_TOP

  15           LOAD_GLOBAL              8 (subprocess)
               LOAD_ATTR               12 (check_output)
               PUSH_NULL
               BUILD_LIST               0
               LOAD_FAST_BORROW         3 (argv)
               LIST_EXTEND              1
               LOAD_CONST              10 ('scan')
               LIST_APPEND              1
               LOAD_FAST_BORROW         2 (path)
               LIST_APPEND              1
               CALL                     1
               STORE_FAST               5 (actual)

  16           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               15 (assertEqual + NULL|self)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (actual, rows)
               CALL                     2
               POP_TOP

  17           LOAD_GLOBAL              8 (subprocess)
               LOAD_ATTR               10 (run)
               PUSH_NULL
               BUILD_LIST               0
               LOAD_FAST_BORROW         3 (argv)
               LIST_EXTEND              1
               LOAD_CONST               7 ('insert')
               LIST_APPEND              1
               LOAD_FAST_BORROW         2 (path)
               LIST_APPEND              1
               LOAD_CONST              11 (b'zz\n')
               LOAD_CONST               8 (True)
               LOAD_CONST              12 (('input', 'capture_output'))
               CALL_KW                  3
               STORE_FAST               6 (failed)

  18           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertNotEqual + NULL|self)
               LOAD_FAST_BORROW         6 (failed)
               LOAD_ATTR               18 (returncode)
               LOAD_SMALL_INT           0
               CALL                     2
               POP_TOP

  19           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               21 (assertIn + NULL|self)
               LOAD_CONST              13 (b'line 1: expected a hexadecimal record')
               LOAD_FAST_BORROW         6 (failed)
               LOAD_ATTR               22 (stderr)
               CALL                     2
               POP_TOP

  10   L2:     LOAD_CONST              14 (None)
               LOAD_CONST              14 (None)
               LOAD_CONST              14 (None)
               CALL                     3
               POP_TOP
               LOAD_CONST              14 (None)
               RETURN_VALUE
       L3:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L4)
               NOT_TAKEN
               RERAISE                  2
       L4:     POP_TOP
       L5:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST              14 (None)
               RETURN_VALUE

  --   L6:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [2] lasti
  L3 to L5 -> L6 [4] lasti

```

### tests/test_heap.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Path',))
              IMPORT_NAME              0 (pathlib)
              IMPORT_FROM              1 (Path)
              STORE_NAME               1 (Path)
              POP_TOP

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('TemporaryDirectory',))
              IMPORT_NAME              2 (tempfile)
              IMPORT_FROM              3 (TemporaryDirectory)
              STORE_NAME               3 (TemporaryDirectory)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               3 (None)
              IMPORT_NAME              4 (unittest)
              STORE_NAME               4 (unittest)

  5           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('append_record', 'scan_records'))
              IMPORT_NAME              5 (pydb_vm.io_layer.heap)
              IMPORT_FROM              6 (append_record)
              STORE_NAME               6 (append_record)
              IMPORT_FROM              7 (scan_records)
              STORE_NAME               7 (scan_records)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('read_record',))
              IMPORT_NAME              8 (pydb_vm.io_layer.page)
              IMPORT_FROM              9 (read_record)
              STORE_NAME               9 (read_record)
              POP_TOP

  7           LOAD_SMALL_INT           0
              LOAD_CONST               6 (('open_page_file', 'page_count', 'read_page'))
              IMPORT_NAME             10 (pydb_vm.io_layer.pager)
              IMPORT_FROM             11 (open_page_file)
              STORE_NAME              11 (open_page_file)
              IMPORT_FROM             12 (page_count)
              STORE_NAME              12 (page_count)
              IMPORT_FROM             13 (read_page)
              STORE_NAME              13 (read_page)
              POP_TOP

 10           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object HeapTests at 0x7db29e04ed30, file "tests/test_heap.py", line 10>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('HeapTests')
              LOAD_NAME                4 (unittest)
              LOAD_ATTR               28 (TestCase)
              CALL                     3
              STORE_NAME              15 (HeapTests)
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object HeapTests at 0x7db29e04ed30, file "tests/test_heap.py", line 10>:
  --           MAKE_CELL                0 (__classdict__)

  10           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('HeapTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          10
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  11           LOAD_CONST               1 (<code object test_append_reopens_and_moves_to_next_page at 0x4bf74e0, file "tests/test_heap.py", line 11>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_append_reopens_and_moves_to_next_page)

  22           LOAD_CONST               2 (<code object test_scan_order_after_reopen_and_corrupt_page at 0x4cd5600, file "tests/test_heap.py", line 22>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_scan_order_after_reopen_and_corrupt_page)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_append_reopens_and_moves_to_next_page at 0x4bf74e0, file "tests/test_heap.py", line 11>:
  11            RESUME                   0

  12            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  13            LOAD_GLOBAL              3 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                CALL                     1
                LOAD_CONST               0 ('heap')
                BINARY_OP               11 (/)
                STORE_FAST               2 (path)

  14            LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (fd)

  15            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (append_record + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_CONST               3 (b'cat')
                CALL                     2
                LOAD_CONST               7 ((0, 0))
                CALL                     2
                POP_TOP

  16            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (append_record + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_CONST               4 (b'')
                CALL                     2
                LOAD_CONST               8 ((0, 1))
                CALL                     2
                POP_TOP

  17            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (append_record + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_GLOBAL             11 (bytes + NULL)
                LOAD_CONST               5 (4076)
                CALL                     1
                CALL                     2
                LOAD_CONST               9 ((1, 0))
                CALL                     2
                POP_TOP

  14    L3:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  18    L4:     LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               3 (fd)

  19            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             13 (page_count + NULL)
                LOAD_FAST_BORROW         3 (fd)
                CALL                     1
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

  20            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             15 (read_record + NULL)
                LOAD_GLOBAL             17 (read_page + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_CONST               3 (b'cat')
                CALL                     2
                POP_TOP

  18    L6:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  12    L7:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               6 (None)
                RETURN_VALUE

  14    L8:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L9)
                NOT_TAKEN
                RERAISE                  2
        L9:     POP_TOP
       L10:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 119 (to L4)

  --   L11:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  18   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 45 (to L7)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  12   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               6 (None)
                RETURN_VALUE

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L16 [2] lasti
  L2 to L3 -> L8 [4] lasti
  L3 to L5 -> L16 [2] lasti
  L5 to L6 -> L12 [4] lasti
  L6 to L7 -> L16 [2] lasti
  L8 to L10 -> L11 [6] lasti
  L10 to L12 -> L16 [2] lasti
  L12 to L14 -> L15 [6] lasti
  L14 to L16 -> L16 [2] lasti
  L16 to L18 -> L19 [4] lasti

Disassembly of <code object test_scan_order_after_reopen_and_corrupt_page at 0x4cd5600, file "tests/test_heap.py", line 22>:
  22            RESUME                   0

  23            BUILD_LIST               0
                LOAD_CONST               7 ((b'\xff\x00', b'', b'zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz', b'last'))
                LIST_EXTEND              1
                STORE_FAST               1 (records)

  24            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               2 (directory)

  25            LOAD_GLOBAL              3 (Path + NULL)
                LOAD_FAST_BORROW         2 (directory)
                CALL                     1
                LOAD_CONST               1 ('heap')
                BINARY_OP               11 (/)
                STORE_FAST               3 (path)

  26            LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         3 (path)
                LOAD_CONST               2 (True)
                LOAD_CONST               3 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               4 (fd)

  27            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (list + NULL)
                LOAD_GLOBAL             11 (scan_records + NULL)
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                CALL                     1
                BUILD_LIST               0
                CALL                     2
                POP_TOP

  28            LOAD_FAST_BORROW         1 (records)
                GET_ITER
        L3:     FOR_ITER                14 (to L4)
                STORE_FAST               5 (payload)

  29            LOAD_GLOBAL             13 (append_record + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 69 (fd, payload)
                CALL                     2
                POP_TOP
                JUMP_BACKWARD           16 (to L3)

  28    L4:     END_FOR
                POP_ITER

  26    L5:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  30    L6:     LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         3 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     STORE_FAST               4 (fd)

  31            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (list + NULL)
                LOAD_GLOBAL             11 (scan_records + NULL)
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                CALL                     1
                LOAD_FAST_BORROW         1 (records)
                CALL                     2
                POP_TOP

  30    L8:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  32    L9:     LOAD_FAST_BORROW         3 (path)
                LOAD_ATTR               15 (open + NULL|self)
                LOAD_CONST               5 ('r+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L10:     STORE_FAST               6 (stream)

  33            LOAD_FAST_BORROW         6 (stream)
                LOAD_ATTR               17 (seek + NULL|self)
                LOAD_CONST               6 (4096)
                CALL                     1
                POP_TOP

  34            LOAD_FAST_BORROW         6 (stream)
                LOAD_ATTR               19 (write + NULL|self)
                LOAD_GLOBAL             21 (bytes + NULL)
                LOAD_SMALL_INT           4
                CALL                     1
                CALL                     1
                POP_TOP

  32   L11:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  35   L12:     LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         3 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L13:     STORE_FAST               4 (fd)

  36            LOAD_GLOBAL             11 (scan_records + NULL)
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                STORE_FAST               7 (rows)

  37            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             23 (next + NULL)
                LOAD_FAST_BORROW         7 (rows)
                CALL                     1
                LOAD_FAST_BORROW         1 (records)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                CALL                     2
                POP_TOP

  38            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             23 (next + NULL)
                LOAD_FAST_BORROW         7 (rows)
                CALL                     1
                LOAD_FAST_BORROW         1 (records)
                LOAD_SMALL_INT           1
                BINARY_OP               26 ([])
                CALL                     2
                POP_TOP

  39            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (assertRaises + NULL|self)
                LOAD_GLOBAL             26 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L14:     POP_TOP

  40            LOAD_GLOBAL             23 (next + NULL)
                LOAD_FAST_BORROW         7 (rows)
                CALL                     1
                POP_TOP

  39   L15:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  35   L16:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  24   L17:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE

  26   L18:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L19)
                NOT_TAKEN
                RERAISE                  2
       L19:     POP_TOP
       L20:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 324 (to L6)

  --   L21:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  30   L22:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L23)
                NOT_TAKEN
                RERAISE                  2
       L23:     POP_TOP
       L24:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 280 (to L9)

  --   L25:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  32   L26:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L27)
                NOT_TAKEN
                RERAISE                  2
       L27:     POP_TOP
       L28:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 222 (to L12)

  --   L29:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  39   L30:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L31)
                NOT_TAKEN
                RERAISE                  2
       L31:     POP_TOP
       L32:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 93 (to L16)

  --   L33:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  35   L34:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L35)
                NOT_TAKEN
                RERAISE                  2
       L35:     POP_TOP
       L36:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 104 (to L17)

  --   L37:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  24   L38:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L39)
                NOT_TAKEN
                RERAISE                  2
       L39:     POP_TOP
       L40:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE

  --   L41:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L38 [2] lasti
  L2 to L5 -> L18 [4] lasti
  L5 to L7 -> L38 [2] lasti
  L7 to L8 -> L22 [4] lasti
  L8 to L10 -> L38 [2] lasti
  L10 to L11 -> L26 [4] lasti
  L11 to L13 -> L38 [2] lasti
  L13 to L14 -> L34 [4] lasti
  L14 to L15 -> L30 [6] lasti
  L15 to L16 -> L34 [4] lasti
  L16 to L17 -> L38 [2] lasti
  L18 to L20 -> L21 [6] lasti
  L20 to L22 -> L38 [2] lasti
  L22 to L24 -> L25 [6] lasti
  L24 to L26 -> L38 [2] lasti
  L26 to L28 -> L29 [6] lasti
  L28 to L30 -> L38 [2] lasti
  L30 to L32 -> L33 [8] lasti
  L32 to L34 -> L34 [4] lasti
  L34 to L36 -> L37 [6] lasti
  L36 to L38 -> L38 [2] lasti
  L38 to L40 -> L41 [4] lasti

```

### tests/test_heap_row.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (unittest)
              STORE_NAME               0 (unittest)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('SimpleNamespace',))
              IMPORT_NAME              1 (types)
              IMPORT_FROM              2 (SimpleNamespace)
              STORE_NAME               2 (SimpleNamespace)
              POP_TOP

  4           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('DEAD', 'INLINE', 'RAW', 'VERSION', 'entry', 'put', 'row_at', 'tombstone'))
              IMPORT_NAME              3 (pydb_vm.io_layer.heap_row)
              IMPORT_FROM              4 (DEAD)
              STORE_NAME               4 (DEAD)
              IMPORT_FROM              5 (INLINE)
              STORE_NAME               5 (INLINE)
              IMPORT_FROM              6 (RAW)
              STORE_NAME               6 (RAW)
              IMPORT_FROM              7 (VERSION)
              STORE_NAME               7 (VERSION)
              IMPORT_FROM              8 (entry)
              STORE_NAME               8 (entry)
              IMPORT_FROM              9 (put)
              STORE_NAME               9 (put)
              IMPORT_FROM             10 (row_at)
              STORE_NAME              10 (row_at)
              IMPORT_FROM             11 (tombstone)
              STORE_NAME              11 (tombstone)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('empty_page', 'insert_record'))
              IMPORT_NAME             12 (pydb_vm.io_layer.page)
              IMPORT_FROM             13 (empty_page)
              STORE_NAME              13 (empty_page)
              IMPORT_FROM             14 (insert_record)
              STORE_NAME              14 (insert_record)
              POP_TOP

  8           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object RowEnvelopeTests at 0x7db29d736bc0, file "tests/test_heap_row.py", line 8>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('RowEnvelopeTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               30 (TestCase)
              CALL                     3
              STORE_NAME              16 (RowEnvelopeTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object RowEnvelopeTests at 0x7db29d736bc0, file "tests/test_heap_row.py", line 8>:
  --           MAKE_CELL                0 (__classdict__)

   8           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('RowEnvelopeTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           8
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

   9           LOAD_CONST               1 (<code object test_legacy_and_typed_rows_share_a_page at 0x4bddb50, file "tests/test_heap_row.py", line 9>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_legacy_and_typed_rows_share_a_page)

  18           LOAD_CONST               2 (<code object test_visibility_uses_birth_and_death_lsns at 0x4bf8750, file "tests/test_heap_row.py", line 18>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_visibility_uses_birth_and_death_lsns)

  27           LOAD_CONST               3 (<code object test_compaction_retains_slot_numbers_and_death_version at 0x4c24c30, file "tests/test_heap_row.py", line 27>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_compaction_retains_slot_numbers_and_death_version)
               LOAD_CONST               4 (())
               STORE_NAME               7 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               8 (__classdictcell__)
               LOAD_CONST               5 (None)
               RETURN_VALUE

Disassembly of <code object test_legacy_and_typed_rows_share_a_page at 0x4bddb50, file "tests/test_heap_row.py", line 9>:
  9           RESUME                   0

 10           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_SMALL_INT           0
              CALL                     1
              STORE_FAST               1 (page)

 11           LOAD_CONST               1 (b'')
              LOAD_CONST               2 (b'OVF1')
              LOAD_GLOBAL              2 (VERSION)
              LOAD_ATTR                4 (pack)
              PUSH_NULL
              LOAD_SMALL_INT           3
              LOAD_SMALL_INT           4
              CALL                     2
              BUILD_TUPLE              3
              GET_ITER
      L1:     FOR_ITER                47 (to L2)
              STORE_FAST               2 (raw)

 12           LOAD_GLOBAL              7 (insert_record + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, raw)
              CALL                     2
              STORE_FAST               3 (slot)

 13           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                9 (assertEqual + NULL|self)
              LOAD_GLOBAL             11 (entry + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 19 (page, slot)
              CALL                     2
              LOAD_GLOBAL             12 (RAW)
              LOAD_FAST_BORROW         2 (raw)
              BUILD_TUPLE              2
              CALL                     2
              POP_TOP
              JUMP_BACKWARD           49 (to L1)

 11   L2:     END_FOR
              POP_ITER

 14           LOAD_GLOBAL              2 (VERSION)
              LOAD_ATTR                4 (pack)
              PUSH_NULL
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           0
              CALL                     2
              LOAD_CONST               2 (b'OVF1')
              BINARY_OP                0 (+)
              STORE_FAST               4 (data)

 15           LOAD_GLOBAL             15 (put + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_GLOBAL             16 (INLINE)
              LOAD_FAST_BORROW         4 (data)
              CALL                     3
              STORE_FAST               3 (slot)

 16           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                9 (assertEqual + NULL|self)
              LOAD_GLOBAL             11 (entry + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 19 (page, slot)
              CALL                     2
              LOAD_GLOBAL             16 (INLINE)
              LOAD_FAST_BORROW         4 (data)
              BUILD_TUPLE              2
              CALL                     2
              POP_TOP
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object test_visibility_uses_birth_and_death_lsns at 0x4bf8750, file "tests/test_heap_row.py", line 18>:
  18           RESUME                   0

  19           LOAD_GLOBAL              1 (empty_page + NULL)
               LOAD_SMALL_INT           0
               CALL                     1
               STORE_FAST               1 (page)

  20           LOAD_GLOBAL              3 (put + NULL)
               LOAD_FAST_BORROW         1 (page)
               LOAD_GLOBAL              4 (INLINE)
               LOAD_GLOBAL              6 (VERSION)
               LOAD_ATTR                8 (pack)
               PUSH_NULL
               LOAD_SMALL_INT           2
               LOAD_SMALL_INT           7
               CALL                     2
               LOAD_CONST               1 (b'visible')
               BINARY_OP                0 (+)
               CALL                     3
               STORE_FAST               2 (slot)

  21           LOAD_CONST               6 (((1, None), (2, b'visible'), (6, b'visible'), (7, None)))
               GET_ITER
       L1:     FOR_ITER                78 (to L4)
               UNPACK_SEQUENCE          2
               STORE_FAST_STORE_FAST   52 (age, wanted)

  22           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               11 (subTest + NULL|self)
               LOAD_FAST_BORROW         3 (age)
               LOAD_CONST               3 (('age',))
               CALL_KW                  1
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L2:     POP_TOP

  23           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               13 (assertEqual + NULL|self)
               LOAD_GLOBAL             15 (row_at + NULL)
               LOAD_GLOBAL             17 (SimpleNamespace + NULL)
               LOAD_FAST_BORROW         3 (age)
               LOAD_CONST               4 (('lsn',))
               CALL_KW                  1
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, slot)
               CALL                     3
               LOAD_FAST_BORROW         4 (wanted)
               CALL                     2
               POP_TOP

  22   L3:     LOAD_CONST               2 (None)
               LOAD_CONST               2 (None)
               LOAD_CONST               2 (None)
               CALL                     3
               POP_TOP
               JUMP_BACKWARD           80 (to L1)

  21   L4:     END_FOR
               POP_ITER

  24           LOAD_GLOBAL             17 (SimpleNamespace + NULL)
               LOAD_SMALL_INT           1
               LOAD_SMALL_INT           2
               LOAD_CONST               5 (('lsn', 'txid'))
               CALL_KW                  2
               STORE_FAST               5 (own_write)

  25           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               13 (assertEqual + NULL|self)
               LOAD_GLOBAL             15 (row_at + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 81 (own_write, page)
               LOAD_FAST_BORROW         2 (slot)
               CALL                     3
               LOAD_CONST               1 (b'visible')
               CALL                     2
               POP_TOP
               LOAD_CONST               2 (None)
               RETURN_VALUE

  22   L5:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L6)
               NOT_TAKEN
               RERAISE                  2
       L6:     POP_TOP
       L7:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               JUMP_BACKWARD          142 (to L1)

  --   L8:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L2 to L3 -> L5 [3] lasti
  L5 to L7 -> L8 [5] lasti

Disassembly of <code object test_compaction_retains_slot_numbers_and_death_version at 0x4c24c30, file "tests/test_heap_row.py", line 27>:
 27           RESUME                   0

 28           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_SMALL_INT           0
              CALL                     1
              STORE_FAST               1 (page)

 29           LOAD_GLOBAL              3 (put + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_GLOBAL              4 (INLINE)
              LOAD_GLOBAL              6 (VERSION)
              LOAD_ATTR                8 (pack)
              PUSH_NULL
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           0
              CALL                     2
              LOAD_CONST               4 (b'xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx')
              BINARY_OP                0 (+)
              CALL                     3
              POP_TOP

 30           LOAD_GLOBAL              3 (put + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_GLOBAL             10 (RAW)
              LOAD_CONST               1 (b'keep')
              CALL                     3
              POP_TOP

 31           LOAD_GLOBAL             13 (tombstone + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_SMALL_INT           0
              LOAD_SMALL_INT           7
              CALL                     3
              STORE_FAST               2 (compact)

 32           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               15 (assertEqual + NULL|self)
              LOAD_GLOBAL             17 (entry + NULL)
              LOAD_FAST_BORROW         2 (compact)
              LOAD_SMALL_INT           0
              CALL                     2
              LOAD_GLOBAL             18 (DEAD)
              LOAD_GLOBAL              6 (VERSION)
              LOAD_ATTR                8 (pack)
              PUSH_NULL
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           7
              CALL                     2
              BUILD_TUPLE              2
              CALL                     2
              POP_TOP

 33           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               15 (assertEqual + NULL|self)
              LOAD_GLOBAL             17 (entry + NULL)
              LOAD_FAST_BORROW         2 (compact)
              LOAD_SMALL_INT           1
              CALL                     2
              LOAD_GLOBAL             10 (RAW)
              LOAD_CONST               1 (b'keep')
              BUILD_TUPLE              2
              CALL                     2
              POP_TOP

 34           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               21 (assertIsNone + NULL|self)
              LOAD_GLOBAL             23 (row_at + NULL)
              LOAD_GLOBAL             25 (SimpleNamespace + NULL)
              LOAD_SMALL_INT           7
              LOAD_CONST               2 (('lsn',))
              CALL_KW                  1
              LOAD_FAST_BORROW         2 (compact)
              LOAD_SMALL_INT           0
              CALL                     3
              CALL                     1
              POP_TOP
              LOAD_CONST               3 (None)
              RETURN_VALUE

```

### tests/test_overflow.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (unittest)
              STORE_NAME               0 (unittest)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('CAPACITY', 'chain_chunks', 'overflow_page', 'read_chunk'))
              IMPORT_NAME              1 (pydb_vm.io_layer.overflow)
              IMPORT_FROM              2 (CAPACITY)
              STORE_NAME               2 (CAPACITY)
              IMPORT_FROM              3 (chain_chunks)
              STORE_NAME               3 (chain_chunks)
              IMPORT_FROM              4 (overflow_page)
              STORE_NAME               4 (overflow_page)
              IMPORT_FROM              5 (read_chunk)
              STORE_NAME               5 (read_chunk)
              POP_TOP

  6           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               3 (<code object OverflowTests at 0x7db29e04ed30, file "tests/test_overflow.py", line 6>)
              MAKE_FUNCTION
              LOAD_CONST               4 ('OverflowTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               7 (OverflowTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object OverflowTests at 0x7db29e04ed30, file "tests/test_overflow.py", line 6>:
  --           MAKE_CELL                0 (__classdict__)

   6           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('OverflowTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           6
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

   7           LOAD_CONST               1 (<code object test_chunk_links_and_boundaries at 0x4c69a00, file "tests/test_overflow.py", line 7>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_chunk_links_and_boundaries)

  17           LOAD_CONST               2 (<code object test_chain_rejects_cycles_missing_pages_and_length_mismatches at 0x4c1fcb0, file "tests/test_overflow.py", line 17>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_chain_rejects_cycles_missing_pages_and_length_mismatches)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_chunk_links_and_boundaries at 0x4c69a00, file "tests/test_overflow.py", line 7>:
   7            RESUME                   0

   8            LOAD_GLOBAL              1 (bytes + NULL)
                LOAD_GLOBAL              2 (CAPACITY)
                CALL                     1
                STORE_FAST               1 (data)

   9            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (read_chunk + NULL)
                LOAD_GLOBAL              9 (overflow_page + NULL)
                LOAD_SMALL_INT           0
                LOAD_SMALL_INT           1
                LOAD_FAST_BORROW         1 (data)
                CALL                     3
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_SMALL_INT           1
                LOAD_FAST_BORROW         1 (data)
                BUILD_TUPLE              2
                CALL                     2
                POP_TOP

  10            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (read_chunk + NULL)
                LOAD_GLOBAL              9 (overflow_page + NULL)
                LOAD_SMALL_INT           1
                LOAD_CONST               1 (None)
                LOAD_CONST               2 (b'x')
                CALL                     3
                LOAD_SMALL_INT           1
                CALL                     2
                LOAD_CONST               3 ((None, b'x'))
                CALL                     2
                POP_TOP

  11            LOAD_SMALL_INT           1
                LOAD_SMALL_INT           1
                LOAD_FAST_BORROW         1 (data)
                BUILD_TUPLE              3
                LOAD_CONST               4 ((1, 0, b'x'))
                LOAD_CONST               5 ((1, None, b''))
                BUILD_TUPLE              3
                GET_ITER
        L1:     FOR_ITER                56 (to L4)
                UNPACK_SEQUENCE          3
                STORE_FAST_STORE_FAST   35 (page_id, link)
                STORE_FAST               4 (payload)

  12            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertRaises + NULL|self)
                LOAD_GLOBAL             12 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  13            LOAD_GLOBAL              9 (overflow_page + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (page_id, link)
                LOAD_FAST_BORROW         4 (payload)
                CALL                     3
                POP_TOP

  12    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           58 (to L1)

  11    L4:     END_FOR
                POP_ITER

  14            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertRaises + NULL|self)
                LOAD_GLOBAL             12 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP

  15            LOAD_GLOBAL              7 (read_chunk + NULL)
                LOAD_GLOBAL              9 (overflow_page + NULL)
                LOAD_SMALL_INT           1
                LOAD_CONST               1 (None)
                LOAD_CONST               2 (b'x')
                CALL                     3
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

  14    L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  12    L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD          140 (to L1)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  14   L11:     PUSH_EXC_INFO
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
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L7 [3] lasti
  L5 to L6 -> L11 [2] lasti
  L7 to L9 -> L10 [5] lasti
  L11 to L13 -> L14 [4] lasti

Disassembly of <code object test_chain_rejects_cycles_missing_pages_and_length_mismatches at 0x4c1fcb0, file "tests/test_overflow.py", line 17>:
  --            MAKE_CELL                4 (pages)

  17            RESUME                   0

  18            LOAD_CONST               0 (b'x')
                LOAD_GLOBAL              0 (CAPACITY)
                BINARY_OP                5 (*)
                STORE_FAST               1 (data)

  19            LOAD_GLOBAL              3 (overflow_page + NULL)
                LOAD_SMALL_INT           0
                LOAD_SMALL_INT           1
                LOAD_FAST_BORROW         1 (data)
                CALL                     3
                LOAD_GLOBAL              3 (overflow_page + NULL)
                LOAD_SMALL_INT           1
                LOAD_CONST               1 (None)
                LOAD_CONST               2 (b'y')
                CALL                     3
                BUILD_LIST               2
                STORE_DEREF              4 (pages)

  20            LOAD_FAST_BORROW         4 (pages)
                BUILD_TUPLE              1
                LOAD_CONST               3 (<code object chunks at 0x7db29d7fd6b0, file "tests/test_overflow.py", line 20>)
                MAKE_FUNCTION
                SET_FUNCTION_ATTRIBUTE   8 (closure)
                STORE_FAST               2 (chunks)

  22            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         2 (chunks)
                PUSH_NULL
                LOAD_GLOBAL              0 (CAPACITY)
                LOAD_SMALL_INT           1
                BINARY_OP                0 (+)
                CALL                     1
                LOAD_FAST_BORROW         1 (data)
                LOAD_CONST               2 (b'y')
                BINARY_OP                0 (+)
                CALL                     2
                POP_TOP

  23            LOAD_GLOBAL              0 (CAPACITY)
                LOAD_GLOBAL              0 (CAPACITY)
                LOAD_SMALL_INT           2
                BINARY_OP                0 (+)
                LOAD_SMALL_INT         100
                LOAD_GLOBAL              0 (CAPACITY)
                BINARY_OP                5 (*)
                BUILD_TUPLE              3
                GET_ITER
        L1:     FOR_ITER                49 (to L4)
                STORE_FAST               3 (total)

  24            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaises + NULL|self)
                LOAD_GLOBAL              8 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  25            LOAD_FAST_BORROW         2 (chunks)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (total)
                CALL                     1
                POP_TOP

  24    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           51 (to L1)

  23    L4:     END_FOR
                POP_ITER

  26            LOAD_GLOBAL              3 (overflow_page + NULL)
                LOAD_SMALL_INT           0
                LOAD_SMALL_INT           7
                LOAD_FAST_BORROW         1 (data)
                CALL                     3
                LOAD_DEREF               4 (pages)
                LOAD_SMALL_INT           0
                STORE_SUBSCR

  27            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaises + NULL|self)
                LOAD_GLOBAL              8 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP

  28            LOAD_FAST_BORROW         2 (chunks)
                PUSH_NULL
                LOAD_GLOBAL              0 (CAPACITY)
                LOAD_SMALL_INT           1
                BINARY_OP                0 (+)
                CALL                     1
                POP_TOP

  27    L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  29    L7:     LOAD_GLOBAL              3 (overflow_page + NULL)
                LOAD_SMALL_INT           0
                LOAD_SMALL_INT           1
                LOAD_FAST_BORROW         1 (data)
                CALL                     3
                LOAD_GLOBAL              3 (overflow_page + NULL)
                LOAD_SMALL_INT           1
                LOAD_SMALL_INT           0
                LOAD_FAST_BORROW         1 (data)
                CALL                     3

  30            LOAD_GLOBAL              3 (overflow_page + NULL)
                LOAD_SMALL_INT           2
                LOAD_CONST               1 (None)
                LOAD_CONST               4 (b'z')
                CALL                     3

  29            BUILD_LIST               3
                LOAD_DEREF               4 (pages)
                LOAD_CONST               5 (slice(None, None, None))
                STORE_SUBSCR

  31            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertRaisesRegex + NULL|self)
                LOAD_GLOBAL              8 (ValueError)
                LOAD_CONST               6 ('cyclic')
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     POP_TOP

  32            LOAD_FAST_BORROW         2 (chunks)
                PUSH_NULL
                LOAD_GLOBAL              0 (CAPACITY)
                LOAD_SMALL_INT           2
                BINARY_OP                5 (*)
                LOAD_SMALL_INT           1
                BINARY_OP                0 (+)
                CALL                     1
                POP_TOP

  31    L9:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  24   L10:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L11)
                NOT_TAKEN
                RERAISE                  2
       L11:     POP_TOP
       L12:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD          251 (to L1)

  --   L13:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  27   L14:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L15)
                NOT_TAKEN
                RERAISE                  2
       L15:     POP_TOP
       L16:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 144 (to L7)

  --   L17:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  31   L18:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L19)
                NOT_TAKEN
                RERAISE                  2
       L19:     POP_TOP
       L20:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L21:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L10 [3] lasti
  L5 to L6 -> L14 [2] lasti
  L8 to L9 -> L18 [2] lasti
  L10 to L12 -> L13 [5] lasti
  L14 to L16 -> L17 [4] lasti
  L18 to L20 -> L21 [4] lasti

Disassembly of <code object chunks at 0x7db29d7fd6b0, file "tests/test_overflow.py", line 20>:
  --           COPY_FREE_VARS           1

  20           RESUME                   0

  21           LOAD_CONST               0 (b'')
               LOAD_ATTR                1 (join + NULL|self)
               LOAD_GLOBAL              3 (chain_chunks + NULL)
               LOAD_SMALL_INT           0
               LOAD_FAST_BORROW         0 (total)
               LOAD_DEREF               1 (pages)
               LOAD_ATTR                4 (__getitem__)
               LOAD_GLOBAL              7 (len + NULL)
               LOAD_DEREF               1 (pages)
               CALL                     1
               CALL                     4
               CALL                     1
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
              LOAD_CONST               2 (('empty_page', 'insert_record', 'read_page_header', 'read_record'))
              IMPORT_NAME              1 (pydb_vm.io_layer.page)
              IMPORT_FROM              2 (empty_page)
              STORE_NAME               2 (empty_page)
              IMPORT_FROM              3 (insert_record)
              STORE_NAME               3 (insert_record)
              IMPORT_FROM              4 (read_page_header)
              STORE_NAME               4 (read_page_header)
              IMPORT_FROM              5 (read_record)
              STORE_NAME               5 (read_record)
              POP_TOP

  6           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               3 (<code object EmptyPageTests at 0x7db29e04ed30, file "tests/test_page.py", line 6>)
              MAKE_FUNCTION
              LOAD_CONST               4 ('EmptyPageTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               7 (EmptyPageTests)

 19           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object ReadPageHeaderTests at 0x7db29d736bc0, file "tests/test_page.py", line 19>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('ReadPageHeaderTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               8 (ReadPageHeaderTests)

 54           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object InsertRecordTests at 0x7db29d7b7dd0, file "tests/test_page.py", line 54>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('InsertRecordTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               9 (InsertRecordTests)

 99           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               9 (<code object ReadRecordTests at 0x7db29d7ea230, file "tests/test_page.py", line 99>)
              MAKE_FUNCTION
              LOAD_CONST              10 ('ReadRecordTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME              10 (ReadRecordTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object EmptyPageTests at 0x7db29e04ed30, file "tests/test_page.py", line 6>:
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

   7           LOAD_CONST               1 (<code object test_binary_layout at 0x7db29d602130, file "tests/test_page.py", line 7>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_binary_layout)

  11           LOAD_CONST               2 (<code object test_page_id_bounds at 0x7db29dfb7a50, file "tests/test_page.py", line 11>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_page_id_bounds)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_binary_layout at 0x7db29d602130, file "tests/test_page.py", line 7>:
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

Disassembly of <code object test_page_id_bounds at 0x7db29dfb7a50, file "tests/test_page.py", line 11>:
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

Disassembly of <code object ReadPageHeaderTests at 0x7db29d736bc0, file "tests/test_page.py", line 19>:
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

  20           LOAD_CONST               1 (<code object test_reads_new_page at 0x7db29dffe1f0, file "tests/test_page.py", line 20>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_reads_new_page)

  27           LOAD_CONST               2 (<code object test_reads_full_page_with_one_record at 0x7db29d64dde0, file "tests/test_page.py", line 27>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_reads_full_page_with_one_record)

  34           LOAD_CONST               3 (<code object test_requires_exactly_one_page at 0x7db29dfb7670, file "tests/test_page.py", line 34>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_requires_exactly_one_page)

  39           LOAD_CONST               4 (<code object test_rejects_impossible_region_boundaries at 0x4ca0d00, file "tests/test_page.py", line 39>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_rejects_impossible_region_boundaries)
               LOAD_CONST               5 (())
               STORE_NAME               8 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               9 (__classdictcell__)
               LOAD_CONST               6 (None)
               RETURN_VALUE

Disassembly of <code object test_reads_new_page at 0x7db29dffe1f0, file "tests/test_page.py", line 20>:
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

Disassembly of <code object test_reads_full_page_with_one_record at 0x7db29d64dde0, file "tests/test_page.py", line 27>:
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

Disassembly of <code object test_requires_exactly_one_page at 0x7db29dfb7670, file "tests/test_page.py", line 34>:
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

Disassembly of <code object test_rejects_impossible_region_boundaries at 0x4ca0d00, file "tests/test_page.py", line 39>:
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

Disassembly of <code object InsertRecordTests at 0x7db29d7b7dd0, file "tests/test_page.py", line 54>:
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

  55           LOAD_CONST               1 (<code object test_two_inserts_preserve_records_and_page_identity at 0x4b9a8e0, file "tests/test_page.py", line 55>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_two_inserts_preserve_records_and_page_identity)

  67           LOAD_CONST               2 (<code object test_record_and_slot_exactly_fill_page at 0x7db29dfb7860, file "tests/test_page.py", line 67>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_record_and_slot_exactly_fill_page)

  75           LOAD_CONST               3 (<code object test_empty_record_still_occupies_a_slot at 0x7db29d70aa30, file "tests/test_page.py", line 75>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_empty_record_still_occupies_a_slot)

  81           LOAD_CONST               4 (<code object test_one_byte_short_preserves_every_byte at 0x7db29d7320d0, file "tests/test_page.py", line 81>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_one_byte_short_preserves_every_byte)

  90           LOAD_CONST               5 (<code object test_invalid_header_preserves_every_byte at 0x7db29dffe5b0, file "tests/test_page.py", line 90>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_invalid_header_preserves_every_byte)
               LOAD_CONST               6 (())
               STORE_NAME               9 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              10 (__classdictcell__)
               LOAD_CONST               7 (None)
               RETURN_VALUE

Disassembly of <code object test_two_inserts_preserve_records_and_page_identity at 0x4b9a8e0, file "tests/test_page.py", line 55>:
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

Disassembly of <code object test_record_and_slot_exactly_fill_page at 0x7db29dfb7860, file "tests/test_page.py", line 67>:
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

Disassembly of <code object test_empty_record_still_occupies_a_slot at 0x7db29d70aa30, file "tests/test_page.py", line 75>:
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

Disassembly of <code object test_one_byte_short_preserves_every_byte at 0x7db29d7320d0, file "tests/test_page.py", line 81>:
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

Disassembly of <code object test_invalid_header_preserves_every_byte at 0x7db29dffe5b0, file "tests/test_page.py", line 90>:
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

Disassembly of <code object ReadRecordTests at 0x7db29d7ea230, file "tests/test_page.py", line 99>:
  --           MAKE_CELL                0 (__classdict__)

  99           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('ReadRecordTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          99
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

 100           LOAD_CONST               1 (<code object test_returns_an_immutable_copy_for_each_slot at 0x4c26cf0, file "tests/test_page.py", line 100>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_returns_an_immutable_copy_for_each_slot)

 111           LOAD_CONST               2 (<code object test_rejects_absent_slots_and_corrupt_bounds at 0x4d07320, file "tests/test_page.py", line 111>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_rejects_absent_slots_and_corrupt_bounds)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_returns_an_immutable_copy_for_each_slot at 0x4c26cf0, file "tests/test_page.py", line 100>:
100           RESUME                   0

101           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_CONST               0 (513)
              CALL                     1
              STORE_FAST               1 (page)

102           LOAD_CONST               6 ((b'', b'cat', b'\x00\xff'))
              GET_ITER
      L1:     FOR_ITER                14 (to L2)
              STORE_FAST               2 (payload)

103           LOAD_GLOBAL              3 (insert_record + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, payload)
              CALL                     2
              POP_TOP
              JUMP_BACKWARD           16 (to L1)

102   L2:     END_FOR
              POP_ITER

104           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (read_record + NULL)
              LOAD_GLOBAL              9 (bytes + NULL)
              LOAD_FAST_BORROW         1 (page)
              CALL                     1
              LOAD_SMALL_INT           0
              CALL                     2
              LOAD_CONST               1 (b'')
              CALL                     2
              POP_TOP

105           LOAD_GLOBAL              7 (read_record + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_SMALL_INT           1
              CALL                     2
              STORE_FAST               3 (saved)

106           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR               11 (assertIsInstance + NULL|self)
              LOAD_FAST_BORROW         3 (saved)
              LOAD_GLOBAL              8 (bytes)
              CALL                     2
              POP_TOP

107           LOAD_CONST               4 (b'dog')
              LOAD_FAST_BORROW         1 (page)
              LOAD_CONST               7 (-3)
              LOAD_CONST               5 (None)
              STORE_SLICE

108           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_FAST_BORROW         3 (saved)
              LOAD_CONST               2 (b'cat')
              CALL                     2
              POP_TOP

109           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                5 (assertEqual + NULL|self)
              LOAD_GLOBAL              7 (read_record + NULL)
              LOAD_FAST_BORROW         1 (page)
              LOAD_SMALL_INT           2
              CALL                     2
              LOAD_CONST               3 (b'\x00\xff')
              CALL                     2
              POP_TOP
              LOAD_CONST               5 (None)
              RETURN_VALUE

Disassembly of <code object test_rejects_absent_slots_and_corrupt_bounds at 0x4d07320, file "tests/test_page.py", line 111>:
 111            RESUME                   0

 112            LOAD_GLOBAL              1 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                STORE_FAST               1 (page)

 113            LOAD_GLOBAL              3 (insert_record + NULL)
                LOAD_FAST_BORROW         1 (page)
                LOAD_CONST               1 (b'x')
                CALL                     2
                POP_TOP

 114            LOAD_CONST               8 ((-1, 1))
                GET_ITER
        L1:     FOR_ITER                87 (to L6)
                STORE_FAST               2 (number)

 115            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (subTest + NULL|self)
                LOAD_FAST_BORROW         2 (number)
                LOAD_CONST               2 (('number',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaises + NULL|self)
                LOAD_GLOBAL              8 (IndexError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

 116            LOAD_GLOBAL             11 (read_record + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (page, number)
                CALL                     2
                POP_TOP

 115    L4:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
        L5:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           89 (to L1)

 114    L6:     END_FOR
                POP_ITER

 117            LOAD_CONST               9 (((4094, 1), (4095, 2), (4097, 0)))
                GET_ITER
        L7:     FOR_ITER               134 (to L12)
                UNPACK_SEQUENCE          2
                STORE_FAST_STORE_FAST   52 (offset, length)

 118            LOAD_FAST_BORROW         3 (offset)
                LOAD_ATTR               13 (to_bytes + NULL|self)
                LOAD_SMALL_INT           2
                LOAD_CONST               4 ('little')
                CALL                     2
                LOAD_FAST_BORROW         4 (length)
                LOAD_ATTR               13 (to_bytes + NULL|self)
                LOAD_SMALL_INT           2
                LOAD_CONST               4 ('little')
                CALL                     2
                BINARY_OP                0 (+)
                LOAD_FAST_BORROW         1 (page)
                LOAD_CONST               5 (slice(16, 20, None))
                STORE_SUBSCR

 119            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (subTest + NULL|self)
                LOAD_FAST_BORROW         3 (offset)
                LOAD_CONST               6 (('offset',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     POP_TOP
                LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaises + NULL|self)
                LOAD_GLOBAL             14 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L9:     POP_TOP

 120            LOAD_GLOBAL             11 (read_record + NULL)
                LOAD_FAST_BORROW         1 (page)
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

 119   L10:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
       L11:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD          136 (to L7)

 117   L12:     END_FOR
                POP_ITER

 121            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaises + NULL|self)
                LOAD_GLOBAL             14 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L13:     POP_TOP

 122            LOAD_GLOBAL             11 (read_record + NULL)
                LOAD_FAST_BORROW         1 (page)
                LOAD_CONST               3 (None)
                LOAD_CONST               7 (-1)
                BINARY_SLICE
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

 121   L14:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

 115   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 223 (to L5)

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 115   L19:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L20)
                NOT_TAKEN
                RERAISE                  2
       L20:     POP_TOP
       L21:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          323 (to L1)

  --   L22:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 119   L23:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L24)
                NOT_TAKEN
                RERAISE                  2
       L24:     POP_TOP
       L25:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 123 (to L11)

  --   L26:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 119   L27:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L28)
                NOT_TAKEN
                RERAISE                  2
       L28:     POP_TOP
       L29:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          270 (to L7)

  --   L30:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 121   L31:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L32)
                NOT_TAKEN
                RERAISE                  2
       L32:     POP_TOP
       L33:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L34:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L19 [3] lasti
  L3 to L4 -> L15 [5] lasti
  L4 to L5 -> L19 [3] lasti
  L8 to L9 -> L27 [3] lasti
  L9 to L10 -> L23 [5] lasti
  L10 to L11 -> L27 [3] lasti
  L13 to L14 -> L31 [2] lasti
  L15 to L17 -> L18 [7] lasti
  L17 to L19 -> L19 [3] lasti
  L19 to L21 -> L22 [5] lasti
  L23 to L25 -> L26 [7] lasti
  L25 to L27 -> L27 [3] lasti
  L27 to L29 -> L30 [5] lasti
  L31 to L33 -> L34 [4] lasti

```

### tests/test_page_file.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (fcntl)
              STORE_NAME               0 (fcntl)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (os)
              STORE_NAME               1 (os)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('Path',))
              IMPORT_NAME              2 (pathlib)
              IMPORT_FROM              3 (Path)
              STORE_NAME               3 (Path)
              POP_TOP

  4           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('TemporaryDirectory',))
              IMPORT_NAME              4 (tempfile)
              IMPORT_FROM              5 (TemporaryDirectory)
              STORE_NAME               5 (TemporaryDirectory)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              6 (unittest)
              STORE_NAME               6 (unittest)

  6           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('patch',))
              IMPORT_NAME              7 (unittest.mock)
              IMPORT_FROM              8 (patch)
              STORE_NAME               8 (patch)
              POP_TOP

  8           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('empty_page',))
              IMPORT_NAME              9 (pydb_vm.io_layer.page)
              IMPORT_FROM             10 (empty_page)
              STORE_NAME              10 (empty_page)
              POP_TOP

  9           LOAD_SMALL_INT           0
              LOAD_CONST               6 (('allocate_page', 'open_page_file', 'page_count', 'read_page', 'write_page'))
              IMPORT_NAME             11 (pydb_vm.io_layer.pager)
              IMPORT_FROM             12 (allocate_page)
              STORE_NAME              12 (allocate_page)
              IMPORT_FROM             13 (open_page_file)
              STORE_NAME              13 (open_page_file)
              IMPORT_FROM             14 (page_count)
              STORE_NAME              14 (page_count)
              IMPORT_FROM             15 (read_page)
              STORE_NAME              15 (read_page)
              IMPORT_FROM             16 (write_page)
              STORE_NAME              16 (write_page)
              POP_TOP

 12           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object PageFileTests at 0x7db29d736bc0, file "tests/test_page_file.py", line 12>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('PageFileTests')
              LOAD_NAME                6 (unittest)
              LOAD_ATTR               34 (TestCase)
              CALL                     3
              STORE_NAME              18 (PageFileTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object PageFileTests at 0x7db29d736bc0, file "tests/test_page_file.py", line 12>:
  --           MAKE_CELL                0 (__classdict__)

  12           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('PageFileTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          12
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  13           LOAD_CONST               1 (<code object test_writer_excludes_writers_and_allows_readers at 0x4c4b0a0, file "tests/test_page_file.py", line 13>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_writer_excludes_writers_and_allows_readers)

  28           LOAD_CONST               2 (<code object test_allocate_after_reopen_and_reject_torn_tail at 0x4c278b0, file "tests/test_page_file.py", line 28>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_allocate_after_reopen_and_reject_torn_tail)

  42           LOAD_CONST               3 (<code object test_partial_append_is_rolled_back at 0x4ca3da0, file "tests/test_page_file.py", line 42>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_partial_append_is_rolled_back)
               LOAD_CONST               4 (())
               STORE_NAME               7 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               8 (__classdictcell__)
               LOAD_CONST               5 (None)
               RETURN_VALUE

Disassembly of <code object test_writer_excludes_writers_and_allows_readers at 0x4c4b0a0, file "tests/test_page_file.py", line 13>:
  13            RESUME                   0

  14            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  15            LOAD_GLOBAL              3 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                CALL                     1
                LOAD_CONST               0 ('database')
                BINARY_OP               11 (/)
                STORE_FAST               2 (path)

  16            LOAD_GLOBAL              5 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                STORE_FAST               3 (page)

  17            LOAD_GLOBAL              7 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               4 (writer)

  18            LOAD_GLOBAL              9 (write_page + NULL)
                LOAD_FAST_BORROW         4 (writer)
                LOAD_SMALL_INT           0
                LOAD_FAST_BORROW         3 (page)
                CALL                     3
                POP_TOP

  19            LOAD_GLOBAL              7 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               5 (reader)

  20            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             13 (read_page + NULL)
                LOAD_FAST_BORROW         5 (reader)
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_FAST_BORROW         3 (page)
                CALL                     2
                POP_TOP

  21            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertRaises + NULL|self)
                LOAD_GLOBAL             16 (BlockingIOError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     POP_TOP

  22            LOAD_GLOBAL             18 (fcntl)
                LOAD_ATTR               20 (flock)
                PUSH_NULL
                LOAD_FAST_BORROW         5 (reader)
                LOAD_GLOBAL             18 (fcntl)
                LOAD_ATTR               22 (LOCK_EX)
                LOAD_GLOBAL             18 (fcntl)
                LOAD_ATTR               24 (LOCK_NB)
                BINARY_OP                7 (|)
                CALL                     2
                POP_TOP

  21    L5:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  19    L6:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  17    L7:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  23    L8:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertRaises + NULL|self)
                LOAD_GLOBAL             26 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L9:     POP_TOP

  24            LOAD_GLOBAL             28 (os)
                LOAD_ATTR               30 (fstat)
                PUSH_NULL
                LOAD_FAST_CHECK          4 (writer)
                CALL                     1
                POP_TOP

  23   L10:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  25   L11:     LOAD_GLOBAL              7 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L12:     STORE_FAST               6 (reopened)

  26            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             13 (read_page + NULL)
                LOAD_FAST_BORROW         6 (reopened)
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_FAST_BORROW         3 (page)
                CALL                     2
                POP_TOP

  25   L13:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  14   L14:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  21   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 160 (to L6)

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  19   L19:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L20)
                NOT_TAKEN
                RERAISE                  2
       L20:     POP_TOP
       L21:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 171 (to L7)

  --   L22:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  17   L23:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L24)
                NOT_TAKEN
                RERAISE                  2
       L24:     POP_TOP
       L25:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 182 (to L8)

  --   L26:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  23   L27:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L28)
                NOT_TAKEN
                RERAISE                  2
       L28:     POP_TOP
       L29:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 141 (to L11)

  --   L30:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  25   L31:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L32)
                NOT_TAKEN
                RERAISE                  2
       L32:     POP_TOP
       L33:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 102 (to L14)

  --   L34:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  14   L35:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L36)
                NOT_TAKEN
                RERAISE                  2
       L36:     POP_TOP
       L37:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L38:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L35 [2] lasti
  L2 to L3 -> L23 [4] lasti
  L3 to L4 -> L19 [6] lasti
  L4 to L5 -> L15 [8] lasti
  L5 to L6 -> L19 [6] lasti
  L6 to L7 -> L23 [4] lasti
  L7 to L9 -> L35 [2] lasti
  L9 to L10 -> L27 [4] lasti
  L10 to L12 -> L35 [2] lasti
  L12 to L13 -> L31 [4] lasti
  L13 to L14 -> L35 [2] lasti
  L15 to L17 -> L18 [10] lasti
  L17 to L19 -> L19 [6] lasti
  L19 to L21 -> L22 [8] lasti
  L21 to L23 -> L23 [4] lasti
  L23 to L25 -> L26 [6] lasti
  L25 to L27 -> L35 [2] lasti
  L27 to L29 -> L30 [6] lasti
  L29 to L31 -> L35 [2] lasti
  L31 to L33 -> L34 [6] lasti
  L33 to L35 -> L35 [2] lasti
  L35 to L37 -> L38 [4] lasti

Disassembly of <code object test_allocate_after_reopen_and_reject_torn_tail at 0x4c278b0, file "tests/test_page_file.py", line 28>:
  28            RESUME                   0

  29            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  30            LOAD_GLOBAL              3 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                CALL                     1
                LOAD_CONST               0 ('database')
                BINARY_OP               11 (/)
                STORE_FAST               2 (path)

  31            LOAD_CONST               7 ((0, 1))
                GET_ITER
        L2:     FOR_ITER                96 (to L5)
                STORE_FAST               3 (page_id)

  32            LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               4 (fd)

  33            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (allocate_page + NULL)
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                LOAD_FAST_BORROW         3 (page_id)
                CALL                     2
                POP_TOP

  34            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             11 (read_page + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 67 (fd, page_id)
                CALL                     2
                LOAD_GLOBAL             13 (empty_page + NULL)
                LOAD_FAST_BORROW         3 (page_id)
                CALL                     1
                CALL                     2
                POP_TOP

  32    L4:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           98 (to L2)

  31    L5:     END_FOR
                POP_ITER

  35            LOAD_GLOBAL              5 (open_page_file + NULL)
                LOAD_FAST_BORROW         2 (path)
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     STORE_FAST               4 (fd)

  36            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             15 (page_count + NULL)
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

  37            LOAD_GLOBAL             16 (os)
                LOAD_ATTR               18 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW         4 (fd)
                LOAD_CONST               4 (b'x')
                LOAD_CONST               5 (8192)
                CALL                     3
                POP_TOP

  38            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertRaises + NULL|self)
                LOAD_GLOBAL             22 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     POP_TOP

  39            LOAD_GLOBAL              9 (allocate_page + NULL)
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                POP_TOP

  38    L8:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  40    L9:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             16 (os)
                LOAD_ATTR               24 (fstat)
                PUSH_NULL
                LOAD_FAST_BORROW         4 (fd)
                CALL                     1
                LOAD_ATTR               26 (st_size)
                LOAD_CONST               6 (8193)
                CALL                     2
                POP_TOP

  35   L10:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  29   L11:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  32   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          306 (to L2)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  38   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 103 (to L9)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  35   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 66 (to L11)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  29   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L3 -> L24 [2] lasti
  L3 to L4 -> L12 [5] lasti
  L4 to L6 -> L24 [2] lasti
  L6 to L7 -> L20 [4] lasti
  L7 to L8 -> L16 [6] lasti
  L8 to L10 -> L20 [4] lasti
  L10 to L11 -> L24 [2] lasti
  L12 to L14 -> L15 [7] lasti
  L14 to L16 -> L24 [2] lasti
  L16 to L18 -> L19 [8] lasti
  L18 to L20 -> L20 [4] lasti
  L20 to L22 -> L23 [6] lasti
  L22 to L24 -> L24 [2] lasti
  L24 to L26 -> L27 [4] lasti

Disassembly of <code object test_partial_append_is_rolled_back at 0x4ca3da0, file "tests/test_page_file.py", line 42>:
  42            RESUME                   0

  43            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  44            LOAD_GLOBAL              3 (open_page_file + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                CALL                     1
                LOAD_CONST               0 ('db')
                BINARY_OP               11 (/)
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('writable',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (fd)

  45            LOAD_GLOBAL              7 (allocate_page + NULL)
                LOAD_FAST_BORROW         2 (fd)
                CALL                     1
                POP_TOP

  46            LOAD_CONST               3 (<code object fail_after_prefix at 0x7db29d7fd6b0, file "tests/test_page_file.py", line 46>)
                MAKE_FUNCTION
                STORE_FAST               3 (fail_after_prefix)

  49            LOAD_GLOBAL              9 (patch + NULL)
                LOAD_CONST               4 ('pydb_vm.io_layer.pager.write_page')
                LOAD_FAST_BORROW         3 (fail_after_prefix)
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  50            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertRaises + NULL|self)
                LOAD_GLOBAL             12 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     POP_TOP

  51            LOAD_GLOBAL              7 (allocate_page + NULL)
                LOAD_FAST_BORROW         2 (fd)
                CALL                     1
                POP_TOP

  50    L5:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP

  49    L6:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP

  52    L7:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertEqual + NULL|self)
                LOAD_GLOBAL             17 (page_count + NULL)
                LOAD_FAST_BORROW         2 (fd)
                CALL                     1
                LOAD_SMALL_INT           1
                CALL                     2
                POP_TOP

  53            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (read_page + NULL)
                LOAD_FAST_BORROW         2 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_GLOBAL             21 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                CALL                     2
                POP_TOP

  44    L8:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP

  43    L9:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               5 (None)
                RETURN_VALUE

  50   L10:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L11)
                NOT_TAKEN
                RERAISE                  2
       L11:     POP_TOP
       L12:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 106 (to L6)

  --   L13:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  49   L14:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L15)
                NOT_TAKEN
                RERAISE                  2
       L15:     POP_TOP
       L16:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 117 (to L7)

  --   L17:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  44   L18:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L19)
                NOT_TAKEN
                RERAISE                  2
       L19:     POP_TOP
       L20:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 64 (to L9)

  --   L21:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  43   L22:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L23)
                NOT_TAKEN
                RERAISE                  2
       L23:     POP_TOP
       L24:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               5 (None)
                RETURN_VALUE

  --   L25:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L22 [2] lasti
  L2 to L3 -> L18 [4] lasti
  L3 to L4 -> L14 [6] lasti
  L4 to L5 -> L10 [8] lasti
  L5 to L6 -> L14 [6] lasti
  L6 to L8 -> L18 [4] lasti
  L8 to L9 -> L22 [2] lasti
  L10 to L12 -> L13 [10] lasti
  L12 to L14 -> L14 [6] lasti
  L14 to L16 -> L17 [8] lasti
  L16 to L18 -> L18 [4] lasti
  L18 to L20 -> L21 [6] lasti
  L20 to L22 -> L22 [2] lasti
  L22 to L24 -> L25 [4] lasti

Disassembly of <code object fail_after_prefix at 0x7db29d7fd6b0, file "tests/test_page_file.py", line 46>:
 46           RESUME                   0

 47           LOAD_GLOBAL              0 (os)
              LOAD_ATTR                2 (pwrite)
              PUSH_NULL
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 2 (target, page)
              LOAD_CONST               0 (slice(None, 64, None))
              BINARY_OP               26 ([])
              LOAD_FAST_BORROW         1 (page_id)
              LOAD_CONST               1 (4096)
              BINARY_OP                5 (*)
              CALL                     3
              POP_TOP

 48           LOAD_GLOBAL              5 (OSError + NULL)
              LOAD_CONST               2 ('simulated write failure')
              CALL                     1
              RAISE_VARARGS            1

```

### tests/test_pager.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (os)
              STORE_NAME               0 (os)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('TemporaryFile',))
              IMPORT_NAME              1 (tempfile)
              IMPORT_FROM              2 (TemporaryFile)
              STORE_NAME               2 (TemporaryFile)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              3 (unittest)
              STORE_NAME               3 (unittest)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('call', 'patch'))
              IMPORT_NAME              4 (unittest.mock)
              IMPORT_FROM              5 (call)
              STORE_NAME               5 (call)
              IMPORT_FROM              6 (patch)
              STORE_NAME               6 (patch)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('read_page', 'write_page'))
              IMPORT_NAME              7 (pydb_vm.io_layer.pager)
              IMPORT_FROM              8 (read_page)
              STORE_NAME               8 (read_page)
              IMPORT_FROM              9 (write_page)
              STORE_NAME               9 (write_page)
              POP_TOP

  9           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object PagerTests at 0x7db29d736bc0, file "tests/test_pager.py", line 9>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('PagerTests')
              LOAD_NAME                3 (unittest)
              LOAD_ATTR               20 (TestCase)
              CALL                     3
              STORE_NAME              11 (PagerTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object PagerTests at 0x7db29d736bc0, file "tests/test_pager.py", line 9>:
  --           MAKE_CELL                0 (__classdict__)

   9           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('PagerTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           9
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  10           LOAD_CONST               1 (<code object test_positional_read_and_truncation at 0x4b49a80, file "tests/test_pager.py", line 10>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_positional_read_and_truncation)

  19           LOAD_CONST               2 (<code object test_interrupted_and_short_read at 0x4c14b10, file "tests/test_pager.py", line 19>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_interrupted_and_short_read)

  25           LOAD_CONST               3 (<code object test_positional_write_preserves_neighbors at 0x4cfc890, file "tests/test_pager.py", line 25>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_positional_write_preserves_neighbors)

  34           LOAD_CONST               4 (<code object test_interrupted_and_short_write at 0x4c4f660, file "tests/test_pager.py", line 34>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_interrupted_and_short_write)

  40           LOAD_CONST               5 (<code object test_write_rejects_wrong_size_or_no_progress at 0x4c5d320, file "tests/test_pager.py", line 40>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_write_rejects_wrong_size_or_no_progress)
               LOAD_CONST               6 (())
               STORE_NAME               9 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              10 (__classdictcell__)
               LOAD_CONST               7 (None)
               RETURN_VALUE

Disassembly of <code object test_positional_read_and_truncation at 0x4b49a80, file "tests/test_pager.py", line 10>:
  10            RESUME                   0

  11            LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (stream)

  12            LOAD_FAST_BORROW         1 (stream)
                LOAD_ATTR                3 (write + NULL|self)
                LOAD_CONST               3 (b'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbx')
                CALL                     1
                POP_TOP

  13            LOAD_FAST_BORROW         1 (stream)
                LOAD_ATTR                5 (seek + NULL|self)
                LOAD_SMALL_INT          17
                CALL                     1
                POP_TOP

  14            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (read_page + NULL)
                LOAD_FAST_BORROW         1 (stream)
                LOAD_ATTR               11 (fileno + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           1
                CALL                     2
                LOAD_GLOBAL             13 (bytearray + NULL)
                LOAD_CONST               2 (b'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb')
                CALL                     1
                CALL                     2
                POP_TOP

  15            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertEqual + NULL|self)
                LOAD_GLOBAL             14 (os)
                LOAD_ATTR               16 (lseek)
                PUSH_NULL
                LOAD_FAST_BORROW         1 (stream)
                LOAD_ATTR               11 (fileno + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             14 (os)
                LOAD_ATTR               18 (SEEK_CUR)
                CALL                     3
                LOAD_SMALL_INT          17
                CALL                     2
                POP_TOP

  16            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertRaises + NULL|self)
                LOAD_GLOBAL             22 (EOFError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  17            LOAD_GLOBAL              9 (read_page + NULL)
                LOAD_FAST_BORROW         1 (stream)
                LOAD_ATTR               11 (fileno + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

  16    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  11    L4:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  16    L5:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L6)
                NOT_TAKEN
                RERAISE                  2
        L6:     POP_TOP
        L7:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 26 (to L4)

  --    L8:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  11    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L9 [2] lasti
  L2 to L3 -> L5 [4] lasti
  L3 to L4 -> L9 [2] lasti
  L5 to L7 -> L8 [6] lasti
  L7 to L9 -> L9 [2] lasti
  L9 to L11 -> L12 [4] lasti

Disassembly of <code object test_interrupted_and_short_read at 0x4c14b10, file "tests/test_pager.py", line 19>:
  19           RESUME                   0

  20           LOAD_GLOBAL              1 (InterruptedError + NULL)
               CALL                     0
               LOAD_CONST               0 (b'abc')
               LOAD_GLOBAL              3 (bytes + NULL)
               LOAD_CONST               1 (4093)
               CALL                     1
               BUILD_LIST               3
               STORE_FAST               1 (replies)

  21           LOAD_GLOBAL              5 (patch + NULL)
               LOAD_CONST               2 ('os.pread')
               LOAD_FAST_BORROW         1 (replies)
               LOAD_CONST               3 (('side_effect',))
               CALL_KW                  2
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     STORE_FAST               2 (pread)

  22           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                7 (assertEqual + NULL|self)
               LOAD_GLOBAL              9 (read_page + NULL)
               LOAD_SMALL_INT           5
               LOAD_SMALL_INT           2
               CALL                     2
               LOAD_CONST               0 (b'abc')
               LOAD_GLOBAL              3 (bytes + NULL)
               LOAD_CONST               1 (4093)
               CALL                     1
               BINARY_OP                0 (+)
               CALL                     2
               POP_TOP

  21   L2:     LOAD_CONST               4 (None)
               LOAD_CONST               4 (None)
               LOAD_CONST               4 (None)
               CALL                     3
               POP_TOP

  23   L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                7 (assertEqual + NULL|self)
               LOAD_FAST_CHECK          2 (pread)
               LOAD_ATTR               10 (call_args_list)
               LOAD_GLOBAL             13 (call + NULL)
               LOAD_SMALL_INT           5
               LOAD_CONST               5 (4096)
               LOAD_CONST               6 (8192)
               CALL                     3
               BUILD_LIST               1
               LOAD_SMALL_INT           2
               BINARY_OP                5 (*)
               LOAD_GLOBAL             13 (call + NULL)
               LOAD_SMALL_INT           5
               LOAD_CONST               1 (4093)
               LOAD_CONST               7 (8195)
               CALL                     3
               BUILD_LIST               1
               BINARY_OP                0 (+)
               CALL                     2
               POP_TOP
               LOAD_CONST               4 (None)
               RETURN_VALUE

  21   L4:     PUSH_EXC_INFO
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
               JUMP_BACKWARD_NO_INTERRUPT 84 (to L3)

  --   L7:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L4 [2] lasti
  L4 to L6 -> L7 [4] lasti

Disassembly of <code object test_positional_write_preserves_neighbors at 0x4cfc890, file "tests/test_pager.py", line 25>:
  25           RESUME                   0

  26           LOAD_GLOBAL              1 (TemporaryFile + NULL)
               CALL                     0
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     STORE_FAST               1 (stream)

  27           LOAD_FAST_BORROW         1 (stream)
               LOAD_ATTR                3 (write + NULL|self)
               LOAD_CONST               0 (b'a')
               LOAD_CONST               1 (12288)
               BINARY_OP                5 (*)
               CALL                     1
               POP_TOP

  28           LOAD_FAST_BORROW         1 (stream)
               LOAD_ATTR                5 (seek + NULL|self)
               LOAD_SMALL_INT          17
               CALL                     1
               POP_TOP

  29           LOAD_GLOBAL              7 (write_page + NULL)
               LOAD_FAST_BORROW         1 (stream)
               LOAD_ATTR                9 (fileno + NULL|self)
               CALL                     0
               LOAD_SMALL_INT           1
               LOAD_GLOBAL             11 (bytearray + NULL)
               LOAD_CONST               3 (b'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb')
               CALL                     1
               CALL                     3
               POP_TOP

  30           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               13 (assertEqual + NULL|self)
               LOAD_GLOBAL             14 (os)
               LOAD_ATTR               16 (lseek)
               PUSH_NULL
               LOAD_FAST_BORROW         1 (stream)
               LOAD_ATTR                9 (fileno + NULL|self)
               CALL                     0
               LOAD_SMALL_INT           0
               LOAD_GLOBAL             14 (os)
               LOAD_ATTR               18 (SEEK_CUR)
               CALL                     3
               LOAD_SMALL_INT          17
               CALL                     2
               POP_TOP

  31           LOAD_FAST_BORROW         1 (stream)
               LOAD_ATTR                5 (seek + NULL|self)
               LOAD_SMALL_INT           0
               CALL                     1
               POP_TOP

  32           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               13 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         1 (stream)
               LOAD_ATTR               21 (read + NULL|self)
               CALL                     0
               LOAD_CONST               4 (b'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')
               CALL                     2
               POP_TOP

  26   L2:     LOAD_CONST               2 (None)
               LOAD_CONST               2 (None)
               LOAD_CONST               2 (None)
               CALL                     3
               POP_TOP
               LOAD_CONST               2 (None)
               RETURN_VALUE
       L3:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L4)
               NOT_TAKEN
               RERAISE                  2
       L4:     POP_TOP
       L5:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST               2 (None)
               RETURN_VALUE

  --   L6:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [2] lasti
  L3 to L5 -> L6 [4] lasti

Disassembly of <code object test_interrupted_and_short_write at 0x4c4f660, file "tests/test_pager.py", line 34>:
  34           RESUME                   0

  35           LOAD_CONST               0 (b'abc')
               LOAD_GLOBAL              1 (bytes + NULL)
               LOAD_CONST               1 (4093)
               CALL                     1
               BINARY_OP                0 (+)
               STORE_FAST               1 (page)

  36           LOAD_GLOBAL              3 (patch + NULL)
               LOAD_CONST               2 ('os.pwrite')
               LOAD_GLOBAL              5 (InterruptedError + NULL)
               CALL                     0
               LOAD_SMALL_INT           3
               LOAD_CONST               1 (4093)
               BUILD_LIST               3
               LOAD_CONST               3 (('side_effect',))
               CALL_KW                  2
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     STORE_FAST               2 (pwrite)

  37           LOAD_GLOBAL              7 (write_page + NULL)
               LOAD_SMALL_INT           7
               LOAD_SMALL_INT           1
               LOAD_FAST_BORROW         1 (page)
               CALL                     3
               POP_TOP

  36   L2:     LOAD_CONST               4 (None)
               LOAD_CONST               4 (None)
               LOAD_CONST               4 (None)
               CALL                     3
               POP_TOP

  38   L3:     LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                9 (assertEqual + NULL|self)
               LOAD_FAST_CHECK          2 (pwrite)
               LOAD_ATTR               10 (call_args_list)
               LOAD_GLOBAL             13 (call + NULL)
               LOAD_SMALL_INT           7
               LOAD_FAST_BORROW         1 (page)
               LOAD_CONST               5 (4096)
               CALL                     3
               BUILD_LIST               1
               LOAD_SMALL_INT           2
               BINARY_OP                5 (*)
               LOAD_GLOBAL             13 (call + NULL)
               LOAD_SMALL_INT           7
               LOAD_FAST_BORROW         1 (page)
               LOAD_CONST               6 (slice(3, None, None))
               BINARY_OP               26 ([])
               LOAD_CONST               7 (4099)
               CALL                     3
               BUILD_LIST               1
               BINARY_OP                0 (+)
               CALL                     2
               POP_TOP
               LOAD_CONST               4 (None)
               RETURN_VALUE

  36   L4:     PUSH_EXC_INFO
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
               JUMP_BACKWARD_NO_INTERRUPT 91 (to L3)

  --   L7:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L4 [2] lasti
  L4 to L6 -> L7 [4] lasti

Disassembly of <code object test_write_rejects_wrong_size_or_no_progress at 0x4c5d320, file "tests/test_pager.py", line 40>:
  40            RESUME                   0

  41            LOAD_GLOBAL              1 (patch + NULL)
                LOAD_CONST               0 ('os.pwrite')
                LOAD_SMALL_INT           0
                LOAD_CONST               1 (('return_value',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (pwrite)

  42            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                3 (assertRaises + NULL|self)
                LOAD_GLOBAL              4 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  43            LOAD_GLOBAL              7 (write_page + NULL)
                LOAD_SMALL_INT           7
                LOAD_SMALL_INT           0
                LOAD_CONST               2 (b'x')
                CALL                     3
                POP_TOP

  42    L3:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  44    L4:     LOAD_FAST_BORROW         1 (pwrite)
                LOAD_ATTR                9 (assert_not_called + NULL|self)
                CALL                     0
                POP_TOP

  45            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                3 (assertRaises + NULL|self)
                LOAD_GLOBAL             10 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP

  46            LOAD_GLOBAL              7 (write_page + NULL)
                LOAD_SMALL_INT           7
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             13 (bytes + NULL)
                LOAD_CONST               4 (4096)
                CALL                     1
                CALL                     3
                POP_TOP

  45    L6:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  41    L7:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  42    L8:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L9)
                NOT_TAKEN
                RERAISE                  2
        L9:     POP_TOP
       L10:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 102 (to L4)

  --   L11:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  45   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 45 (to L7)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  41   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L16 [2] lasti
  L2 to L3 -> L8 [4] lasti
  L3 to L5 -> L16 [2] lasti
  L5 to L6 -> L12 [4] lasti
  L6 to L7 -> L16 [2] lasti
  L8 to L10 -> L11 [6] lasti
  L10 to L12 -> L16 [2] lasti
  L12 to L14 -> L15 [6] lasti
  L14 to L16 -> L16 [2] lasti
  L16 to L18 -> L19 [4] lasti

```

### tests/test_pool.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (tempfile)
              STORE_NAME               0 (tempfile)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (unittest)
              STORE_NAME               1 (unittest)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('patch',))
              IMPORT_NAME              2 (unittest.mock)
              IMPORT_FROM              3 (patch)
              STORE_NAME               3 (patch)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('BufferPool',))
              IMPORT_NAME              4 (pydb_vm.buffer.pool)
              IMPORT_FROM              5 (BufferPool)
              STORE_NAME               5 (BufferPool)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('read_page', 'write_page'))
              IMPORT_NAME              6 (pydb_vm.io_layer.pager)
              IMPORT_FROM              7 (read_page)
              STORE_NAME               7 (read_page)
              IMPORT_FROM              8 (write_page)
              STORE_NAME               8 (write_page)
              POP_TOP

  7           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('empty_page',))
              IMPORT_NAME              9 (pydb_vm.io_layer.page)
              IMPORT_FROM             10 (empty_page)
              STORE_NAME              10 (empty_page)
              POP_TOP

 10           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               6 (<code object PoolTests at 0x7db29d70aa30, file "tests/test_pool.py", line 10>)
              MAKE_FUNCTION
              LOAD_CONST               7 ('PoolTests')
              LOAD_NAME                1 (unittest)
              LOAD_ATTR               22 (TestCase)
              CALL                     3
              STORE_NAME              12 (PoolTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object PoolTests at 0x7db29d70aa30, file "tests/test_pool.py", line 10>:
  --           MAKE_CELL                0 (__classdict__)

  10           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('PoolTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          10
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  11           LOAD_NAME                4 (patch)
               PUSH_NULL
               LOAD_CONST               1 ('pydb_vm.buffer.pool.read_page')
               LOAD_NAME                5 (bytearray)
               PUSH_NULL
               LOAD_CONST               2 (4096)
               CALL                     1
               LOAD_CONST               3 (('return_value',))
               CALL_KW                  2

  12           LOAD_CONST               4 (<code object test_nested_pins_release_after_exception at 0x4c70040, file "tests/test_pool.py", line 11>)
               MAKE_FUNCTION

  11           CALL                     0

  12           STORE_NAME               6 (test_nested_pins_release_after_exception)

  21           LOAD_NAME                4 (patch)
               PUSH_NULL
               LOAD_CONST               1 ('pydb_vm.buffer.pool.read_page')
               LOAD_CONST               5 (<code object <lambda> at 0x7db29d76d200, file "tests/test_pool.py", line 21>)
               MAKE_FUNCTION
               LOAD_CONST               6 (('side_effect',))
               CALL_KW                  2

  22           LOAD_CONST               7 (<code object test_lru2_and_pinned_victims at 0x4c0dc30, file "tests/test_pool.py", line 21>)
               MAKE_FUNCTION

  21           CALL                     0

  22           STORE_NAME               7 (test_lru2_and_pinned_victims)

  38           LOAD_CONST               8 (<code object test_dirty_eviction_and_explicit_flush at 0x4c71590, file "tests/test_pool.py", line 38>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_dirty_eviction_and_explicit_flush)

  54           LOAD_NAME                4 (patch)
               PUSH_NULL
               LOAD_CONST               9 ('pydb_vm.buffer.pool.write_page')
               CALL                     1

  55           LOAD_NAME                4 (patch)
               PUSH_NULL
               LOAD_CONST               1 ('pydb_vm.buffer.pool.read_page')
               LOAD_CONST              10 (<code object <lambda> at 0x7db29d76ff00, file "tests/test_pool.py", line 55>)
               MAKE_FUNCTION
               LOAD_CONST               6 (('side_effect',))
               CALL_KW                  2

  56           LOAD_CONST              11 (<code object test_wal_and_page_write_failures_preserve_dirty_victim at 0x4b825d0, file "tests/test_pool.py", line 54>)
               MAKE_FUNCTION

  55           CALL                     0

  54           CALL                     0

  56           STORE_NAME               9 (test_wal_and_page_write_failures_preserve_dirty_victim)

  84           LOAD_NAME                4 (patch)
               PUSH_NULL
               LOAD_CONST               1 ('pydb_vm.buffer.pool.read_page')
               LOAD_CONST              12 (<code object <lambda> at 0x7db29d6d4030, file "tests/test_pool.py", line 84>)
               MAKE_FUNCTION
               LOAD_CONST               6 (('side_effect',))
               CALL_KW                  2

  85           LOAD_CONST              13 (<code object test_oldest_unpinned_single_touch_frame_goes_first at 0x4c69a00, file "tests/test_pool.py", line 84>)
               MAKE_FUNCTION

  84           CALL                     0

  85           STORE_NAME              10 (test_oldest_unpinned_single_touch_frame_goes_first)

  95           LOAD_NAME                4 (patch)
               PUSH_NULL
               LOAD_CONST               1 ('pydb_vm.buffer.pool.read_page')
               LOAD_CONST              14 (<code object <lambda> at 0x7db29d6d4120, file "tests/test_pool.py", line 95>)
               MAKE_FUNCTION
               LOAD_CONST               6 (('side_effect',))
               CALL_KW                  2

  96           LOAD_CONST              15 (<code object test_successful_requests_account_for_hits_misses_and_evictions at 0x4be85c0, file "tests/test_pool.py", line 95>)
               MAKE_FUNCTION

  95           CALL                     0

  96           STORE_NAME              11 (test_successful_requests_account_for_hits_misses_and_evictions)
               LOAD_CONST              16 (())
               STORE_NAME              12 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              13 (__classdictcell__)
               LOAD_CONST              17 (None)
               RETURN_VALUE

Disassembly of <code object test_nested_pins_release_after_exception at 0x4c70040, file "tests/test_pool.py", line 11>:
  11            RESUME                   0

  13            LOAD_GLOBAL              1 (BufferPool + NULL)
                LOAD_SMALL_INT           5
                LOAD_SMALL_INT           1
                CALL                     2
                STORE_FAST               2 (pool)

  14            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST_LOAD_FAST    48 (outer, self)
                LOAD_ATTR                5 (assertRaises + NULL|self)
                LOAD_GLOBAL              6 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  15            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               4 (inner)

  16            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertIs + NULL|self)
                LOAD_FAST_BORROW         3 (outer)
                LOAD_ATTR               10 (obj)
                LOAD_FAST_BORROW         4 (inner)
                LOAD_ATTR               10 (obj)
                CALL                     2
                POP_TOP

  17            LOAD_GLOBAL              7 (ValueError + NULL)
                LOAD_CONST               1 ('cancel read')
                CALL                     1
                RAISE_VARARGS            1

  15    L4:     PUSH_EXC_INFO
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
                JUMP_FORWARD             3 (to L8)

  --    L7:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  15    L8:     NOP

  14    L9:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L14)
       L10:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L11)
                NOT_TAKEN
                RERAISE                  2
       L11:     POP_TOP
       L12:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L14)

  --   L13:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  14   L14:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L19)
       L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L19)

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  18   L19:     LOAD_FAST                0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST                2 (pool)
                LOAD_ATTR               14 (frames)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_ATTR               16 (pins)
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

  19            LOAD_FAST                1 (read)
                LOAD_ATTR               19 (assert_called_once_with + NULL|self)
                LOAD_SMALL_INT           5
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE
ExceptionTable:
  L1 to L2 -> L15 [2] lasti
  L2 to L3 -> L10 [4] lasti
  L3 to L4 -> L4 [6] lasti
  L4 to L6 -> L7 [8] lasti
  L6 to L8 -> L10 [4] lasti
  L9 to L10 -> L15 [2] lasti
  L10 to L12 -> L13 [6] lasti
  L12 to L14 -> L15 [2] lasti
  L15 to L17 -> L18 [4] lasti

Disassembly of <code object <lambda> at 0x7db29d76d200, file "tests/test_pool.py", line 21>:
 21           RESUME                   0
              LOAD_GLOBAL              1 (bytearray + NULL)
              LOAD_CONST               0 (4096)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object test_lru2_and_pinned_victims at 0x4c0dc30, file "tests/test_pool.py", line 21>:
  21            RESUME                   0

  23            LOAD_GLOBAL              1 (BufferPool + NULL)
                LOAD_SMALL_INT           5
                LOAD_SMALL_INT           2
                CALL                     2
                STORE_FAST               2 (pool)

  24            LOAD_CONST               3 ((0, 0, 1, 2))
                GET_ITER
        L1:     FOR_ITER                38 (to L4)
                STORE_FAST               3 (key)

  25            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_FAST_BORROW         3 (key)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  26    L3:     NOP

  25            LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           40 (to L1)

  24    L4:     END_FOR
                POP_ITER

  27            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (set + NULL)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                8 (frames)
                CALL                     1
                LOAD_SMALL_INT           0
                LOAD_SMALL_INT           2
                BUILD_SET                2
                CALL                     2
                POP_TOP

  28            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           2
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     POP_TOP

  29            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertRaises + NULL|self)
                LOAD_GLOBAL             12 (BufferError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     POP_TOP
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           3
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     POP_TOP

  30    L9:     NOP

  29   L10:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L11:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  28   L12:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L13:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  31   L14:     LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           3
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L15:     POP_TOP

  32            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (set + NULL)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                8 (frames)
                CALL                     1
                LOAD_SMALL_INT           2
                LOAD_SMALL_INT           3
                BUILD_SET                2
                CALL                     2
                POP_TOP

  31   L16:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  33   L17:     LOAD_GLOBAL             15 (OSError + NULL)
                LOAD_CONST               2 ('unreadable')
                CALL                     1
                LOAD_FAST_BORROW         1 (read)
                STORE_ATTR               8 (side_effect)

  34            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertRaises + NULL|self)
                LOAD_GLOBAL             14 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L18:     POP_TOP
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           4
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L19:     POP_TOP

  35   L20:     NOP

  34   L21:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L22:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  36   L23:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (set + NULL)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                8 (frames)
                CALL                     1
                LOAD_SMALL_INT           2
                LOAD_SMALL_INT           3
                BUILD_SET                2
                CALL                     2
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  25   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          443 (to L1)

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  29   L28:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L29)
                NOT_TAKEN
                RERAISE                  2
       L29:     POP_TOP
       L30:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 265 (to L11)

  --   L31:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  29   L32:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L33)
                NOT_TAKEN
                RERAISE                  2
       L33:     POP_TOP
       L34:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 277 (to L12)

  --   L35:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  28   L36:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L37)
                NOT_TAKEN
                RERAISE                  2
       L37:     POP_TOP
       L38:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 289 (to L13)

  --   L39:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  28   L40:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L41)
                NOT_TAKEN
                RERAISE                  2
       L41:     POP_TOP
       L42:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 301 (to L14)

  --   L43:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  31   L44:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L45)
                NOT_TAKEN
                RERAISE                  2
       L45:     POP_TOP
       L46:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 247 (to L17)

  --   L47:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  34   L48:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L49)
                NOT_TAKEN
                RERAISE                  2
       L49:     POP_TOP
       L50:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 185 (to L22)

  --   L51:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  34   L52:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L53)
                NOT_TAKEN
                RERAISE                  2
       L53:     POP_TOP
       L54:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 196 (to L23)

  --   L55:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L24 [3] lasti
  L5 to L6 -> L40 [2] lasti
  L6 to L7 -> L36 [4] lasti
  L7 to L8 -> L32 [6] lasti
  L8 to L9 -> L28 [8] lasti
  L10 to L11 -> L32 [6] lasti
  L11 to L12 -> L36 [4] lasti
  L12 to L13 -> L40 [2] lasti
  L15 to L16 -> L44 [2] lasti
  L18 to L19 -> L52 [2] lasti
  L19 to L20 -> L48 [4] lasti
  L21 to L22 -> L52 [2] lasti
  L24 to L26 -> L27 [5] lasti
  L28 to L30 -> L31 [10] lasti
  L30 to L32 -> L32 [6] lasti
  L32 to L34 -> L35 [8] lasti
  L34 to L36 -> L36 [4] lasti
  L36 to L38 -> L39 [6] lasti
  L38 to L40 -> L40 [2] lasti
  L40 to L42 -> L43 [4] lasti
  L44 to L46 -> L47 [4] lasti
  L48 to L50 -> L51 [6] lasti
  L50 to L52 -> L52 [2] lasti
  L52 to L54 -> L55 [4] lasti

Disassembly of <code object test_dirty_eviction_and_explicit_flush at 0x4c71590, file "tests/test_pool.py", line 38>:
  38            RESUME                   0

  39            LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                2 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (file)

  40            LOAD_FAST_BORROW         1 (file)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                STORE_FAST               2 (fd)

  41            LOAD_CONST               4 ((0, 1))
                GET_ITER
        L2:     FOR_ITER                24 (to L3)
                STORE_FAST               3 (key)

  42            LOAD_GLOBAL              7 (write_page + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (fd, key)
                LOAD_GLOBAL              9 (empty_page + NULL)
                LOAD_FAST_BORROW         3 (key)
                CALL                     1
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           26 (to L2)

  41    L3:     END_FOR
                POP_ITER

  43            LOAD_GLOBAL             11 (BufferPool + NULL)
                LOAD_FAST_BORROW         2 (fd)
                LOAD_SMALL_INT           1
                CALL                     2
                STORE_FAST               4 (pool)

  44            LOAD_FAST_BORROW         4 (pool)
                LOAD_ATTR               13 (pin + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('write',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     STORE_FAST               5 (page)

  45            LOAD_SMALL_INT          42
                LOAD_FAST_BORROW         5 (page)
                LOAD_CONST               5 (-1)
                STORE_SUBSCR

  46            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertRaises + NULL|self)
                LOAD_GLOBAL             16 (BufferError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP

  47            LOAD_FAST_BORROW         4 (pool)
                LOAD_ATTR               19 (flush + NULL|self)
                CALL                     0
                POP_TOP

  46    L6:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  44    L7:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  48    L8:     LOAD_FAST_BORROW         4 (pool)
                LOAD_ATTR               13 (pin + NULL|self)
                LOAD_SMALL_INT           1
                LOAD_CONST               1 (True)
                LOAD_CONST               2 (('write',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L9:     STORE_FAST               5 (page)

  49            LOAD_SMALL_INT          99
                LOAD_FAST_BORROW         5 (page)
                LOAD_CONST               5 (-1)
                STORE_SUBSCR

  48   L10:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  50   L11:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertEqual + NULL|self)
                LOAD_GLOBAL             23 (read_page + NULL)
                LOAD_FAST_BORROW         2 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_CONST               5 (-1)
                BINARY_OP               26 ([])
                LOAD_SMALL_INT          42
                CALL                     2
                POP_TOP

  51            LOAD_FAST_BORROW         4 (pool)
                LOAD_ATTR               19 (flush + NULL|self)
                CALL                     0
                POP_TOP

  52            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertEqual + NULL|self)
                LOAD_GLOBAL             23 (read_page + NULL)
                LOAD_FAST_BORROW         2 (fd)
                LOAD_SMALL_INT           1
                CALL                     2
                LOAD_CONST               5 (-1)
                BINARY_OP               26 ([])
                LOAD_SMALL_INT          99
                CALL                     2
                POP_TOP

  39   L12:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  46   L13:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L14)
                NOT_TAKEN
                RERAISE                  2
       L14:     POP_TOP
       L15:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 161 (to L7)

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  44   L17:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L18)
                NOT_TAKEN
                RERAISE                  2
       L18:     POP_TOP
       L19:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 172 (to L8)

  --   L20:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  48   L21:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L22)
                NOT_TAKEN
                RERAISE                  2
       L22:     POP_TOP
       L23:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 150 (to L11)

  --   L24:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  39   L25:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L26)
                NOT_TAKEN
                RERAISE                  2
       L26:     POP_TOP
       L27:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L28:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L4 -> L25 [2] lasti
  L4 to L5 -> L17 [4] lasti
  L5 to L6 -> L13 [6] lasti
  L6 to L7 -> L17 [4] lasti
  L7 to L9 -> L25 [2] lasti
  L9 to L10 -> L21 [4] lasti
  L10 to L12 -> L25 [2] lasti
  L13 to L15 -> L16 [8] lasti
  L15 to L17 -> L17 [4] lasti
  L17 to L19 -> L20 [6] lasti
  L19 to L21 -> L25 [2] lasti
  L21 to L23 -> L24 [6] lasti
  L23 to L25 -> L25 [2] lasti
  L25 to L27 -> L28 [4] lasti

Disassembly of <code object <lambda> at 0x7db29d76ff00, file "tests/test_pool.py", line 55>:
 55           RESUME                   0
              LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_FAST_BORROW         1 (key)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object test_wal_and_page_write_failures_preserve_dirty_victim at 0x4b825d0, file "tests/test_pool.py", line 54>:
  --            MAKE_CELL                0 (self)
                MAKE_CELL                8 (calls)

  54            RESUME                   0

  57            BUILD_LIST               0
                STORE_DEREF              8 (calls)

  59            LOAD_FAST_BORROW         8 (calls)
                LOAD_FAST_BORROW         0 (self)
                BUILD_TUPLE              2
                LOAD_CONST               0 (<code object wal_barrier at 0x7db29d62cab0, file "tests/test_pool.py", line 59>)
                MAKE_FUNCTION
                SET_FUNCTION_ATTRIBUTE   8 (closure)
                STORE_FAST               3 (wal_barrier)

  65            LOAD_FAST_BORROW         8 (calls)
                BUILD_TUPLE              1
                LOAD_CONST               1 (<code object page_write at 0x7db29d660030, file "tests/test_pool.py", line 65>)
                MAKE_FUNCTION
                SET_FUNCTION_ATTRIBUTE   8 (closure)
                STORE_FAST               4 (page_write)

  70            LOAD_FAST_BORROW_LOAD_FAST_BORROW 66 (page_write, write)
                STORE_ATTR               0 (side_effect)

  71            LOAD_GLOBAL              3 (BufferPool + NULL)
                LOAD_SMALL_INT           5
                LOAD_SMALL_INT           1
                LOAD_FAST_BORROW         3 (wal_barrier)
                LOAD_CONST               2 (('before_write',))
                CALL_KW                  3
                STORE_FAST               5 (pool)

  72            LOAD_FAST_BORROW         5 (pool)
                LOAD_ATTR                5 (pin + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_CONST               3 (True)
                LOAD_CONST               4 (('write',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               6 (page)

  73            LOAD_SMALL_INT          42
                LOAD_FAST_BORROW         6 (page)
                LOAD_CONST               6 (-1)
                STORE_SUBSCR

  72    L2:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP

  74    L3:     LOAD_GLOBAL              7 (range + NULL)
                LOAD_SMALL_INT           2
                CALL                     1
                GET_ITER
        L4:     FOR_ITER               158 (to L11)
                STORE_FAST               7 (_)

  75            LOAD_DEREF               0 (self)
                LOAD_ATTR                9 (assertRaises + NULL|self)
                LOAD_GLOBAL             10 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP
                LOAD_FAST_BORROW         5 (pool)
                LOAD_ATTR                5 (pin + NULL|self)
                LOAD_SMALL_INT           1
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     POP_TOP

  76    L7:     NOP

  75    L8:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP
        L9:     LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP

  77   L10:     LOAD_DEREF               0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_GLOBAL             15 (set + NULL)
                LOAD_FAST_BORROW         5 (pool)
                LOAD_ATTR               16 (frames)
                CALL                     1
                LOAD_SMALL_INT           0
                BUILD_SET                1
                CALL                     2
                POP_TOP

  78            LOAD_DEREF               0 (self)
                LOAD_ATTR               19 (assertTrue + NULL|self)
                LOAD_FAST_BORROW         5 (pool)
                LOAD_ATTR               16 (frames)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_ATTR               20 (dirty)
                CALL                     1
                POP_TOP
                JUMP_BACKWARD          160 (to L4)

  74   L11:     END_FOR
                POP_ITER

  79            LOAD_FAST_BORROW         5 (pool)
                LOAD_ATTR                5 (pin + NULL|self)
                LOAD_SMALL_INT           1
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L12:     POP_TOP

  80   L13:     NOP

  79            LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                LOAD_CONST               5 (None)
                CALL                     3
                POP_TOP

  81   L14:     LOAD_DEREF               0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_DEREF               8 (calls)
                BUILD_LIST               0
                LOAD_CONST               7 ((('wal', 0, 42), ('wal', 0, 42), ('page', 0, 42), ('wal', 0, 42), ('page', 0, 42)))
                LIST_EXTEND              1
                CALL                     2
                POP_TOP
                LOAD_CONST               5 (None)
                RETURN_VALUE

  72   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 246 (to L3)

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  75   L19:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L20)
                NOT_TAKEN
                RERAISE                  2
       L20:     POP_TOP
       L21:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 186 (to L9)

  --   L22:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  75   L23:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L24)
                NOT_TAKEN
                RERAISE                  2
       L24:     POP_TOP
       L25:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 197 (to L10)

  --   L26:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  79   L27:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L28)
                NOT_TAKEN
                RERAISE                  2
       L28:     POP_TOP
       L29:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 95 (to L14)

  --   L30:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L15 [2] lasti
  L5 to L6 -> L23 [3] lasti
  L6 to L7 -> L19 [5] lasti
  L8 to L9 -> L23 [3] lasti
  L12 to L13 -> L27 [2] lasti
  L15 to L17 -> L18 [4] lasti
  L19 to L21 -> L22 [7] lasti
  L21 to L23 -> L23 [3] lasti
  L23 to L25 -> L26 [5] lasti
  L27 to L29 -> L30 [4] lasti

Disassembly of <code object wal_barrier at 0x7db29d62cab0, file "tests/test_pool.py", line 59>:
  --           COPY_FREE_VARS           2

  59           RESUME                   0

  60           LOAD_DEREF               3 (self)
               LOAD_ATTR                1 (assertTrue + NULL|self)
               LOAD_FAST_BORROW         1 (image)
               LOAD_ATTR                2 (readonly)
               CALL                     1
               POP_TOP

  61           LOAD_DEREF               2 (calls)
               LOAD_ATTR                5 (append + NULL|self)
               LOAD_CONST               0 ('wal')
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (key, image)
               LOAD_CONST               3 (-1)
               BINARY_OP               26 ([])
               BUILD_TUPLE              3
               CALL                     1
               POP_TOP

  62           LOAD_GLOBAL              7 (len + NULL)
               LOAD_DEREF               2 (calls)
               CALL                     1
               LOAD_SMALL_INT           1
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE       12 (to L1)
               NOT_TAKEN

  63           LOAD_GLOBAL              9 (OSError + NULL)
               LOAD_CONST               1 ('log sync failed')
               CALL                     1
               RAISE_VARARGS            1

  62   L1:     LOAD_CONST               2 (None)
               RETURN_VALUE

Disassembly of <code object page_write at 0x7db29d660030, file "tests/test_pool.py", line 65>:
  --           COPY_FREE_VARS           1

  65           RESUME                   0

  66           LOAD_DEREF               3 (calls)
               LOAD_ATTR                1 (append + NULL|self)
               LOAD_CONST               0 ('page')
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (key, image)
               LOAD_CONST               3 (-1)
               BINARY_OP               26 ([])
               BUILD_TUPLE              3
               CALL                     1
               POP_TOP

  67           LOAD_GLOBAL              3 (len + NULL)
               LOAD_DEREF               3 (calls)
               CALL                     1
               LOAD_SMALL_INT           3
               COMPARE_OP              88 (bool(==))
               POP_JUMP_IF_FALSE       12 (to L1)
               NOT_TAKEN

  68           LOAD_GLOBAL              5 (OSError + NULL)
               LOAD_CONST               1 ('page write failed')
               CALL                     1
               RAISE_VARARGS            1

  67   L1:     LOAD_CONST               2 (None)
               RETURN_VALUE

Disassembly of <code object <lambda> at 0x7db29d6d4030, file "tests/test_pool.py", line 84>:
 84           RESUME                   0
              LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_FAST_BORROW         1 (key)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object test_oldest_unpinned_single_touch_frame_goes_first at 0x4c69a00, file "tests/test_pool.py", line 84>:
  84            RESUME                   0

  86            LOAD_GLOBAL              1 (BufferPool + NULL)
                LOAD_SMALL_INT           5
                LOAD_SMALL_INT           3
                CALL                     2
                STORE_FAST               2 (pool)

  87            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     POP_TOP

  88            LOAD_CONST               2 ((1, 2, 3, 4))
                GET_ITER
        L2:     FOR_ITER                38 (to L6)
                STORE_FAST               3 (key)

  89            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_FAST_BORROW         3 (key)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  90    L4:     NOP

  89    L5:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           40 (to L2)

  88    L6:     END_FOR
                POP_ITER

  91            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (set + NULL)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                8 (frames)
                CALL                     1
                BUILD_SET                0
                LOAD_CONST               3 (frozenset({0, 3, 4}))
                SET_UPDATE               1
                CALL                     2
                POP_TOP

  87    L7:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  92    L8:     LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           5
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L9:     POP_TOP

  93            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                5 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (set + NULL)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                8 (frames)
                CALL                     1
                BUILD_SET                0
                LOAD_CONST               4 (frozenset({3, 4, 5}))
                SET_UPDATE               1
                CALL                     2
                POP_TOP

  92   L10:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  89   L11:     PUSH_EXC_INFO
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
                JUMP_BACKWARD          181 (to L2)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  87   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 111 (to L8)

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  92   L19:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L20)
                NOT_TAKEN
                RERAISE                  2
       L20:     POP_TOP
       L21:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L22:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L3 -> L15 [2] lasti
  L3 to L4 -> L11 [5] lasti
  L5 to L7 -> L15 [2] lasti
  L9 to L10 -> L19 [2] lasti
  L11 to L13 -> L14 [7] lasti
  L13 to L15 -> L15 [2] lasti
  L15 to L17 -> L18 [4] lasti
  L19 to L21 -> L22 [4] lasti

Disassembly of <code object <lambda> at 0x7db29d6d4120, file "tests/test_pool.py", line 95>:
 95           RESUME                   0
              LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_FAST_BORROW         1 (key)
              CALL                     1
              RETURN_VALUE

Disassembly of <code object test_successful_requests_account_for_hits_misses_and_evictions at 0x4be85c0, file "tests/test_pool.py", line 95>:
  95            RESUME                   0

  97            LOAD_GLOBAL              1 (BufferPool + NULL)
                LOAD_SMALL_INT           5
                LOAD_SMALL_INT           2
                CALL                     2
                STORE_FAST               2 (pool)

  98            LOAD_CONST               3 ((0, 0, 1, 2, 0))
                GET_ITER
        L1:     FOR_ITER                38 (to L4)
                STORE_FAST               3 (key)

  99            LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_FAST_BORROW         3 (key)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

 100    L3:     NOP

  99            LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           40 (to L1)

  98    L4:     END_FOR
                POP_ITER

 101            LOAD_GLOBAL              5 (EOFError + NULL)
                LOAD_CONST               2 ('no fourth page')
                CALL                     1
                LOAD_FAST_BORROW         1 (read)
                STORE_ATTR               3 (side_effect)

 102            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertRaises + NULL|self)
                LOAD_GLOBAL              4 (EOFError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR                3 (pin + NULL|self)
                LOAD_SMALL_INT           3
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     POP_TOP

 103    L7:     NOP

 102    L8:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
        L9:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

 104   L10:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR               12 (hits)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR               14 (misses)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR               16 (evictions)
                LOAD_FAST_BORROW         2 (pool)
                LOAD_ATTR               18 (peak_frames)
                BUILD_TUPLE              4

 105            LOAD_CONST               4 ((2, 3, 1, 2))

 104            CALL                     2
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  99   L11:     PUSH_EXC_INFO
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
                JUMP_BACKWARD          212 (to L1)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 102   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 108 (to L9)

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 102   L19:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L20)
                NOT_TAKEN
                RERAISE                  2
       L20:     POP_TOP
       L21:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 119 (to L10)

  --   L22:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L11 [3] lasti
  L5 to L6 -> L19 [2] lasti
  L6 to L7 -> L15 [4] lasti
  L8 to L9 -> L19 [2] lasti
  L11 to L13 -> L14 [5] lasti
  L15 to L17 -> L18 [6] lasti
  L17 to L19 -> L19 [2] lasti
  L19 to L21 -> L22 [4] lasti

```

### tests/test_snapshot.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('TemporaryDirectory', 'TemporaryFile'))
              IMPORT_NAME              0 (tempfile)
              IMPORT_FROM              1 (TemporaryDirectory)
              STORE_NAME               1 (TemporaryDirectory)
              IMPORT_FROM              2 (TemporaryFile)
              STORE_NAME               2 (TemporaryFile)
              POP_TOP

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('Path',))
              IMPORT_NAME              3 (pathlib)
              IMPORT_FROM              4 (Path)
              STORE_NAME               4 (Path)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               3 (None)
              IMPORT_NAME              5 (unittest)
              STORE_NAME               5 (unittest)

  5           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('Database',))
              IMPORT_NAME              6 (pydb_vm.database)
              IMPORT_FROM              7 (Database)
              STORE_NAME               7 (Database)
              POP_TOP

  6           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('empty_page',))
              IMPORT_NAME              8 (pydb_vm.io_layer.page)
              IMPORT_FROM              9 (empty_page)
              STORE_NAME               9 (empty_page)
              POP_TOP

  7           LOAD_SMALL_INT           0
              LOAD_CONST               6 (('Snapshot', 'Transaction'))
              IMPORT_NAME             10 (pydb_vm.io_layer.snapshot)
              IMPORT_FROM             11 (Snapshot)
              STORE_NAME              11 (Snapshot)
              IMPORT_FROM             12 (Transaction)
              STORE_NAME              12 (Transaction)
              POP_TOP

  8           LOAD_SMALL_INT           0
              LOAD_CONST               7 (('WalWriter',))
              IMPORT_NAME             13 (pydb_vm.io_layer.wal)
              IMPORT_FROM             14 (WalWriter)
              STORE_NAME              14 (WalWriter)
              POP_TOP

 11           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               8 (<code object SnapshotTests at 0x7db29d6216b0, file "tests/test_snapshot.py", line 11>)
              MAKE_FUNCTION
              LOAD_CONST               9 ('SnapshotTests')
              LOAD_NAME                5 (unittest)
              LOAD_ATTR               30 (TestCase)
              CALL                     3
              STORE_NAME              16 (SnapshotTests)
              LOAD_CONST               3 (None)
              RETURN_VALUE

Disassembly of <code object SnapshotTests at 0x7db29d6216b0, file "tests/test_snapshot.py", line 11>:
  --           MAKE_CELL                0 (__classdict__)

  11           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('SnapshotTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          11
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  12           LOAD_CONST               1 (<code object test_old_prefix_retains_the_old_image at 0x4bd7ce0, file "tests/test_snapshot.py", line 12>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_old_prefix_retains_the_old_image)

  21           LOAD_CONST               2 (<code object test_staged_rewrites_replace_one_private_image at 0x4cd5600, file "tests/test_snapshot.py", line 21>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_staged_rewrites_replace_one_private_image)

  34           LOAD_CONST               3 (<code object test_new_page_images_stream_into_one_wal_transaction at 0x4b98df0, file "tests/test_snapshot.py", line 34>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_new_page_images_stream_into_one_wal_transaction)

  45           LOAD_CONST               4 (<code object test_reads_legacy_pages_without_wal at 0x4ca0d00, file "tests/test_snapshot.py", line 45>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_reads_legacy_pages_without_wal)

  52           LOAD_CONST               5 (<code object test_snapshot_spans_writer_and_abort_has_no_visible_pages at 0x4cdd670, file "tests/test_snapshot.py", line 52>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_snapshot_spans_writer_and_abort_has_no_visible_pages)

  71           LOAD_CONST               6 (<code object test_tiny_pool_reuses_snapshots_without_sharing_mutable_bytes at 0x4cddff0, file "tests/test_snapshot.py", line 71>)
               MAKE_FUNCTION
               STORE_NAME               9 (test_tiny_pool_reuses_snapshots_without_sharing_mutable_bytes)
               LOAD_CONST               7 (())
               STORE_NAME              10 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              11 (__classdictcell__)
               LOAD_CONST               8 (None)
               RETURN_VALUE

Disassembly of <code object test_old_prefix_retains_the_old_image at 0x4bd7ce0, file "tests/test_snapshot.py", line 12>:
  12            RESUME                   0

  13            LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (db)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (wal)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               3 (index)

  14            LOAD_GLOBAL              3 (WalWriter + NULL)
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                STORE_FAST               4 (writer)

  15            LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR                7 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL              9 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                POP_TOP

  16            LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               10 (end)
                STORE_FAST               5 (end)

  17            LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR                7 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL              9 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                LOAD_SMALL_INT           1
                LOAD_GLOBAL              9 (empty_page + NULL)
                LOAD_SMALL_INT           1
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               2
                CALL                     1
                POP_TOP

  18            LOAD_GLOBAL             13 (Snapshot + NULL)
                LOAD_FAST_BORROW         1 (db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         3 (index)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         5 (end)
                CALL                     4
                STORE_FAST               6 (view)

  19            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         6 (view)
                LOAD_ATTR               16 (lsn)
                LOAD_FAST_BORROW         6 (view)
                LOAD_ATTR               18 (page_count)
                LOAD_FAST_BORROW         6 (view)
                LOAD_ATTR               21 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_SMALL_INT           4
                BINARY_OP               26 ([])
                BUILD_TUPLE              3
                LOAD_CONST               2 ((2, 1, 1))
                CALL                     2
                POP_TOP

  13    L4:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
        L5:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
        L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE
        L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 34 (to L5)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  13   L11:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 45 (to L6)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  13   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L15 [2] lasti
  L2 to L3 -> L11 [4] lasti
  L3 to L4 -> L7 [6] lasti
  L4 to L5 -> L11 [4] lasti
  L5 to L6 -> L15 [2] lasti
  L7 to L9 -> L10 [8] lasti
  L9 to L11 -> L11 [4] lasti
  L11 to L13 -> L14 [6] lasti
  L13 to L15 -> L15 [2] lasti
  L15 to L17 -> L18 [4] lasti

Disassembly of <code object test_staged_rewrites_replace_one_private_image at 0x4cd5600, file "tests/test_snapshot.py", line 21>:
  21            RESUME                   0

  22            LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (db)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (wal)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               3 (index)

  23            LOAD_GLOBAL              3 (WalWriter + NULL)
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                STORE_FAST               4 (writer)

  24            LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR                7 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL              9 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                POP_TOP

  25            LOAD_GLOBAL             11 (Snapshot + NULL)
                LOAD_FAST_BORROW         1 (db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         3 (index)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               12 (end)
                CALL                     4
                STORE_FAST               5 (view)

  26            LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     STORE_FAST               6 (staged)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               7 (mapping)

  27            LOAD_GLOBAL             15 (Transaction + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 86 (view, staged)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         7 (mapping)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     3
                STORE_FAST               8 (tx)

  28            LOAD_CONST               2 ((30, 31))
                GET_ITER
        L6:     FOR_ITER                42 (to L7)
                STORE_FAST               9 (value)

  29            LOAD_FAST_BORROW         8 (tx)
                LOAD_ATTR               17 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                STORE_FAST              10 (page)

  30            LOAD_FAST_BORROW_LOAD_FAST_BORROW 154 (value, page)
                LOAD_CONST               3 (-1)
                STORE_SUBSCR

  31            LOAD_FAST_BORROW         8 (tx)
                LOAD_ATTR               19 (write + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_FAST_BORROW        10 (page)
                CALL                     2
                POP_TOP
                JUMP_BACKWARD           44 (to L6)

  28    L7:     END_FOR
                POP_ITER

  32            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         8 (tx)
                LOAD_ATTR               17 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_CONST               3 (-1)
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         8 (tx)
                LOAD_ATTR               12 (end)
                LOAD_FAST_BORROW         5 (view)
                LOAD_ATTR               17 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_CONST               3 (-1)
                BINARY_OP               26 ([])
                BUILD_TUPLE              3
                LOAD_CONST               4 ((31, 4096, 0))
                CALL                     2
                POP_TOP

  26    L8:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
        L9:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  22   L10:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L11:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L12:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  26   L13:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L14)
                NOT_TAKEN
                RERAISE                  2
       L14:     POP_TOP
       L15:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 50 (to L9)

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  26   L17:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L18)
                NOT_TAKEN
                RERAISE                  2
       L18:     POP_TOP
       L19:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 61 (to L10)

  --   L20:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  22   L21:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L22)
                NOT_TAKEN
                RERAISE                  2
       L22:     POP_TOP
       L23:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 72 (to L11)

  --   L24:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  22   L25:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L26)
                NOT_TAKEN
                RERAISE                  2
       L26:     POP_TOP
       L27:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 83 (to L12)

  --   L28:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  22   L29:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L30)
                NOT_TAKEN
                RERAISE                  2
       L30:     POP_TOP
       L31:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L32:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L29 [2] lasti
  L2 to L3 -> L25 [4] lasti
  L3 to L4 -> L21 [6] lasti
  L4 to L5 -> L17 [8] lasti
  L5 to L8 -> L13 [10] lasti
  L8 to L9 -> L17 [8] lasti
  L9 to L10 -> L21 [6] lasti
  L10 to L11 -> L25 [4] lasti
  L11 to L12 -> L29 [2] lasti
  L13 to L15 -> L16 [12] lasti
  L15 to L17 -> L17 [8] lasti
  L17 to L19 -> L20 [10] lasti
  L19 to L21 -> L21 [6] lasti
  L21 to L23 -> L24 [8] lasti
  L23 to L25 -> L25 [4] lasti
  L25 to L27 -> L28 [6] lasti
  L27 to L29 -> L29 [2] lasti
  L29 to L31 -> L32 [4] lasti

Disassembly of <code object test_new_page_images_stream_into_one_wal_transaction at 0x4b98df0, file "tests/test_snapshot.py", line 34>:
  34            RESUME                   0

  35            LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (db)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (wal)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               3 (index)

  36            LOAD_GLOBAL              3 (Snapshot + NULL)
                LOAD_FAST_BORROW         1 (db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         3 (index)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           0
                CALL                     4
                STORE_FAST               4 (base)

  37            LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     STORE_FAST               5 (staged)
                LOAD_GLOBAL              1 (TemporaryFile + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               6 (mapping)

  38            LOAD_GLOBAL              7 (Transaction + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 69 (base, staged)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         6 (mapping)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     3
                STORE_FAST               7 (tx)

  39            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         7 (tx)
                LOAD_ATTR               11 (allocate + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         7 (tx)
                LOAD_ATTR               11 (allocate + NULL|self)
                CALL                     0
                BUILD_LIST               2
                LOAD_SMALL_INT           0
                LOAD_SMALL_INT           1
                BUILD_LIST               2
                CALL                     2
                POP_TOP

  40            LOAD_GLOBAL             13 (WalWriter + NULL)
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                STORE_FAST               8 (writer)

  41            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         8 (writer)
                LOAD_ATTR               15 (commit + NULL|self)
                LOAD_FAST_BORROW         7 (tx)
                LOAD_ATTR               17 (images + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_SMALL_INT           3
                CALL                     2
                POP_TOP

  37    L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
        L7:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  42    L8:     LOAD_GLOBAL              3 (Snapshot + NULL)
                LOAD_FAST_BORROW         1 (db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         2 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         3 (index)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_FAST_CHECK          8 (writer)
                LOAD_ATTR               18 (end)
                CALL                     4
                STORE_FAST               9 (view)

  43            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         9 (view)
                LOAD_ATTR               20 (page_count)
                LOAD_FAST_BORROW         9 (view)
                LOAD_ATTR               23 (read + NULL|self)
                LOAD_SMALL_INT           1
                CALL                     1
                LOAD_SMALL_INT           4
                BINARY_OP               26 ([])
                BUILD_TUPLE              2
                LOAD_CONST               2 ((2, 2))
                CALL                     2
                POP_TOP

  35    L9:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L10:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
       L11:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  37   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 168 (to L7)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  37   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 179 (to L8)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  35   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 72 (to L10)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  35   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 83 (to L11)

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  35   L28:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L29)
                NOT_TAKEN
                RERAISE                  2
       L29:     POP_TOP
       L30:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L31:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L28 [2] lasti
  L2 to L3 -> L24 [4] lasti
  L3 to L4 -> L20 [6] lasti
  L4 to L5 -> L16 [8] lasti
  L5 to L6 -> L12 [10] lasti
  L6 to L7 -> L16 [8] lasti
  L7 to L9 -> L20 [6] lasti
  L9 to L10 -> L24 [4] lasti
  L10 to L11 -> L28 [2] lasti
  L12 to L14 -> L15 [12] lasti
  L14 to L16 -> L16 [8] lasti
  L16 to L18 -> L19 [10] lasti
  L18 to L20 -> L20 [6] lasti
  L20 to L22 -> L23 [8] lasti
  L22 to L24 -> L24 [4] lasti
  L24 to L26 -> L27 [6] lasti
  L26 to L28 -> L28 [2] lasti
  L28 to L30 -> L31 [4] lasti

Disassembly of <code object test_reads_legacy_pages_without_wal at 0x4ca0d00, file "tests/test_snapshot.py", line 45>:
  45            RESUME                   0

  46            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  47            LOAD_GLOBAL              3 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('data')
                CALL                     2
                STORE_FAST               2 (path)

  48            LOAD_FAST_BORROW         2 (path)
                LOAD_ATTR                5 (write_bytes + NULL|self)
                LOAD_GLOBAL              7 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                CALL                     1
                POP_TOP

  49            LOAD_GLOBAL              9 (Database + NULL)
                LOAD_FAST_BORROW         2 (path)
                CALL                     1
                LOAD_ATTR               11 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (view)

  50            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         3 (view)
                LOAD_ATTR               15 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_GLOBAL              7 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                CALL                     2
                POP_TOP

  49    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  46    L4:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  49    L5:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L6)
                NOT_TAKEN
                RERAISE                  2
        L6:     POP_TOP
        L7:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 26 (to L4)

  --    L8:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  46    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L9 [2] lasti
  L2 to L3 -> L5 [4] lasti
  L3 to L4 -> L9 [2] lasti
  L5 to L7 -> L8 [6] lasti
  L7 to L9 -> L9 [2] lasti
  L9 to L11 -> L12 [4] lasti

Disassembly of <code object test_snapshot_spans_writer_and_abort_has_no_visible_pages at 0x4cdd670, file "tests/test_snapshot.py", line 52>:
  52            RESUME                   0

  53            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  54            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('data')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (database)

  55            LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  56            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR               11 (allocate + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

  55    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  57    L4:     LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR               13 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               4 (old)

  58            LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     STORE_FAST               3 (tx)

  59            LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR               15 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                STORE_FAST               5 (page)

  60            LOAD_SMALL_INT          97
                LOAD_FAST_BORROW         5 (page)
                LOAD_CONST               3 (-1)
                STORE_SUBSCR

  61            LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR               17 (write + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_FAST_BORROW         5 (page)
                CALL                     2
                POP_TOP

  62            LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR               11 (allocate + NULL|self)
                CALL                     0
                POP_TOP

  58    L7:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  63    L8:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (old)
                LOAD_ATTR               18 (page_count)
                LOAD_FAST_BORROW         4 (old)
                LOAD_ATTR               15 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_CONST               3 (-1)
                BINARY_OP               26 ([])
                BUILD_TUPLE              2
                LOAD_CONST               4 ((1, 0))
                CALL                     2
                POP_TOP

  57    L9:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  64   L10:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertRaises + NULL|self)
                LOAD_GLOBAL             22 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L11:     POP_TOP
                LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L12:     STORE_FAST               3 (tx)

  65            LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR               11 (allocate + NULL|self)
                CALL                     0
                POP_TOP

  66            LOAD_GLOBAL             23 (ValueError + NULL)
                LOAD_CONST               2 ('abort')
                CALL                     1
                RAISE_VARARGS            1

  55   L13:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L14)
                NOT_TAKEN
                RERAISE                  2
       L14:     POP_TOP
       L15:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 273 (to L4)

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  58   L17:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L18)
                NOT_TAKEN
                RERAISE                  2
       L18:     POP_TOP
       L19:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 178 (to L8)

  --   L20:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  57   L21:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L22)
                NOT_TAKEN
                RERAISE                  2
       L22:     POP_TOP
       L23:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 137 (to L10)

  --   L24:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  64   L25:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L26)
                NOT_TAKEN
                RERAISE                  2
       L26:     POP_TOP
       L27:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L29)

  --   L28:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  64   L29:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L34)
       L30:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L31)
                NOT_TAKEN
                RERAISE                  2
       L31:     POP_TOP
       L32:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L34)

  --   L33:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  67   L34:     LOAD_FAST                0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST                2 (database)
                LOAD_ATTR               25 (checkpoint + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           5
                CALL                     2
                POP_TOP

  68            LOAD_FAST                2 (database)
                LOAD_ATTR               13 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L35:     STORE_FAST               6 (new)

  69            LOAD_FAST                0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_FAST                6 (new)
                LOAD_ATTR               18 (page_count)
                LOAD_FAST                6 (new)
                LOAD_ATTR               15 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_CONST               3 (-1)
                BINARY_OP               26 ([])
                BUILD_TUPLE              2
                LOAD_CONST               5 ((2, 97))
                CALL                     2
                POP_TOP

  68   L36:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L41)
       L37:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L38)
                NOT_TAKEN
                RERAISE                  2
       L38:     POP_TOP
       L39:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L41)

  --   L40:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  53   L41:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE
       L42:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L43)
                NOT_TAKEN
                RERAISE                  2
       L43:     POP_TOP
       L44:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L45:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L42 [2] lasti
  L2 to L3 -> L13 [4] lasti
  L3 to L5 -> L42 [2] lasti
  L5 to L6 -> L21 [4] lasti
  L6 to L7 -> L17 [6] lasti
  L7 to L9 -> L21 [4] lasti
  L9 to L11 -> L42 [2] lasti
  L11 to L12 -> L30 [4] lasti
  L12 to L13 -> L25 [6] lasti
  L13 to L15 -> L16 [6] lasti
  L15 to L17 -> L42 [2] lasti
  L17 to L19 -> L20 [8] lasti
  L19 to L21 -> L21 [4] lasti
  L21 to L23 -> L24 [6] lasti
  L23 to L25 -> L42 [2] lasti
  L25 to L27 -> L28 [8] lasti
  L27 to L29 -> L30 [4] lasti
  L29 to L30 -> L42 [2] lasti
  L30 to L32 -> L33 [6] lasti
  L32 to L35 -> L42 [2] lasti
  L35 to L36 -> L37 [4] lasti
  L36 to L37 -> L42 [2] lasti
  L37 to L39 -> L40 [6] lasti
  L39 to L41 -> L42 [2] lasti
  L42 to L44 -> L45 [4] lasti

Disassembly of <code object test_tiny_pool_reuses_snapshots_without_sharing_mutable_bytes at 0x4cddff0, file "tests/test_snapshot.py", line 71>:
  71            RESUME                   0

  72            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  73            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                LOAD_SMALL_INT           1
                LOAD_CONST               1 (('pool_capacity',))
                CALL_KW                  2
                STORE_FAST               2 (database)

  74            LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  75            LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR                9 (allocate + NULL|self)
                CALL                     0
                POP_TOP

  76            LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR                9 (allocate + NULL|self)
                CALL                     0
                POP_TOP

  74    L3:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  77    L4:     LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR               11 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               4 (snap)

  78            LOAD_SMALL_INT          42
                LOAD_FAST_BORROW         4 (snap)
                LOAD_ATTR               13 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_CONST               3 (-1)
                STORE_SUBSCR

  79            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (snap)
                LOAD_ATTR               13 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                LOAD_CONST               3 (-1)
                BINARY_OP               26 ([])
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

  80            LOAD_FAST_BORROW         4 (snap)
                LOAD_ATTR               13 (read + NULL|self)
                LOAD_SMALL_INT           1
                CALL                     1
                POP_TOP

  81            LOAD_FAST_BORROW         4 (snap)
                LOAD_ATTR               13 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                POP_TOP

  77    L6:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  82    L7:     LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR               11 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     STORE_FAST               5 (same)

  83            LOAD_FAST_BORROW         5 (same)
                LOAD_ATTR               13 (read + NULL|self)
                LOAD_SMALL_INT           0
                CALL                     1
                POP_TOP

  82    L9:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  84   L10:     LOAD_FAST_BORROW         2 (database)
                LOAD_ATTR               16 (pool)
                STORE_FAST               6 (pool)

  85            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               15 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         6 (pool)
                LOAD_ATTR               18 (hits)
                LOAD_FAST_BORROW         6 (pool)
                LOAD_ATTR               20 (misses)
                LOAD_FAST_BORROW         6 (pool)
                LOAD_ATTR               22 (evictions)
                LOAD_FAST_BORROW         6 (pool)
                LOAD_ATTR               24 (peak_frames)
                BUILD_TUPLE              4
                LOAD_CONST               4 ((2, 3, 2, 1))
                CALL                     2
                POP_TOP

  72   L11:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  74   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 278 (to L4)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  77   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 170 (to L7)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  82   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 139 (to L10)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  72   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L24 [2] lasti
  L2 to L3 -> L12 [4] lasti
  L3 to L5 -> L24 [2] lasti
  L5 to L6 -> L16 [4] lasti
  L6 to L8 -> L24 [2] lasti
  L8 to L9 -> L20 [4] lasti
  L9 to L11 -> L24 [2] lasti
  L12 to L14 -> L15 [6] lasti
  L14 to L16 -> L24 [2] lasti
  L16 to L18 -> L19 [6] lasti
  L18 to L20 -> L24 [2] lasti
  L20 to L22 -> L23 [6] lasti
  L22 to L24 -> L24 [2] lasti
  L24 to L26 -> L27 [4] lasti

```

### tests/test_table.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (('Database',))
              IMPORT_NAME              0 (pydb_vm.database)
              IMPORT_FROM              1 (Database)
              STORE_NAME               1 (Database)
              POP_TOP

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('DIRECTORY', 'END', 'ROOT', 'Heap', 'directory_fields', 'directory_page'))
              IMPORT_NAME              2 (pydb_vm.io_layer.table)
              IMPORT_FROM              3 (DIRECTORY)
              STORE_NAME               3 (DIRECTORY)
              IMPORT_FROM              4 (END)
              STORE_NAME               4 (END)
              IMPORT_FROM              5 (ROOT)
              STORE_NAME               5 (ROOT)
              IMPORT_FROM              6 (Heap)
              STORE_NAME               6 (Heap)
              IMPORT_FROM              7 (directory_fields)
              STORE_NAME               7 (directory_fields)
              IMPORT_FROM              8 (directory_page)
              STORE_NAME               8 (directory_page)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('Path',))
              IMPORT_NAME              9 (pathlib)
              IMPORT_FROM             10 (Path)
              STORE_NAME              10 (Path)
              POP_TOP

  4           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('TemporaryDirectory',))
              IMPORT_NAME             11 (tempfile)
              IMPORT_FROM             12 (TemporaryDirectory)
              STORE_NAME              12 (TemporaryDirectory)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               5 (None)
              IMPORT_NAME             13 (unittest)
              STORE_NAME              13 (unittest)

  8           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               6 (<code object TableTests at 0x7db29e04ed30, file "tests/test_table.py", line 8>)
              MAKE_FUNCTION
              LOAD_CONST               7 ('TableTests')
              LOAD_NAME               13 (unittest)
              LOAD_ATTR               28 (TestCase)
              CALL                     3
              STORE_NAME              15 (TableTests)

 18           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               8 (<code object DirectoryTests at 0x7db29d6216b0, file "tests/test_table.py", line 18>)
              MAKE_FUNCTION
              LOAD_CONST               9 ('DirectoryTests')
              LOAD_NAME               13 (unittest)
              LOAD_ATTR               28 (TestCase)
              CALL                     3
              STORE_NAME              16 (DirectoryTests)
              LOAD_CONST               5 (None)
              RETURN_VALUE

Disassembly of <code object TableTests at 0x7db29e04ed30, file "tests/test_table.py", line 8>:
  --           MAKE_CELL                0 (__classdict__)

   8           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('TableTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           8
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

   9           LOAD_CONST               1 (<code object test_empty_root_reopens at 0x4c5d320, file "tests/test_table.py", line 9>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_empty_root_reopens)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_empty_root_reopens at 0x4c5d320, file "tests/test_table.py", line 9>:
   9            RESUME                   0

  10            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  11            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  12            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  13            LOAD_GLOBAL              8 (Heap)
                LOAD_ATTR               10 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (tx)
                CALL                     1
                LOAD_ATTR               12 (root)
                STORE_FAST               4 (root)

  12    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  14    L4:     LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               15 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               5 (view)

  15            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (next + NULL)
                LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST_BORROW         5 (view)
                LOAD_FAST_CHECK          4 (root)
                CALL                     2
                LOAD_ATTR               21 (directories + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_SMALL_INT           2
                BINARY_OP               26 ([])
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

  14    L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  10    L7:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  12    L8:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L9)
                NOT_TAKEN
                RERAISE                  2
        L9:     POP_TOP
       L10:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 117 (to L4)

  --   L11:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  14   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 45 (to L7)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  10   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L16 [2] lasti
  L2 to L3 -> L8 [4] lasti
  L3 to L5 -> L16 [2] lasti
  L5 to L6 -> L12 [4] lasti
  L6 to L7 -> L16 [2] lasti
  L8 to L10 -> L11 [6] lasti
  L10 to L12 -> L16 [2] lasti
  L12 to L14 -> L15 [6] lasti
  L14 to L16 -> L16 [2] lasti
  L16 to L18 -> L19 [4] lasti

Disassembly of <code object DirectoryTests at 0x7db29d6216b0, file "tests/test_table.py", line 18>:
  --           MAKE_CELL                0 (__classdict__)

  18           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('DirectoryTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          18
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  19           LOAD_CONST               1 (<code object test_directory_fields_and_invalid_links at 0x4c51ff0, file "tests/test_table.py", line 19>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_directory_fields_and_invalid_links)

  26           LOAD_CONST               2 (<code object test_free_space_map_tracks_exact_fit_and_new_page at 0x4b9cd80, file "tests/test_table.py", line 26>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_free_space_map_tracks_exact_fit_and_new_page)

  35           LOAD_CONST               3 (<code object test_inline_rows_survive_abort_and_reopen at 0x4bf63c0, file "tests/test_table.py", line 35>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_inline_rows_survive_abort_and_reopen)

  49           LOAD_CONST               4 (<code object test_overflow_snapshot_reopens_with_exact_binary_payload at 0x4c4dfa0, file "tests/test_table.py", line 49>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_overflow_snapshot_reopens_with_exact_binary_payload)

  61           LOAD_CONST               5 (<code object test_released_overflow_page_is_reallocated at 0x4cfc890, file "tests/test_table.py", line 61>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_released_overflow_page_is_reallocated)

  71           LOAD_CONST               6 (<code object test_inline_delete_reuses_space_and_keeps_other_rid at 0x4bdd7b0, file "tests/test_table.py", line 71>)
               MAKE_FUNCTION
               STORE_NAME               9 (test_inline_delete_reuses_space_and_keeps_other_rid)

  83           LOAD_CONST               7 (<code object test_old_snapshot_survives_overflow_delete_and_page_reuse at 0x4d000d0, file "tests/test_table.py", line 83>)
               MAKE_FUNCTION
               STORE_NAME              10 (test_old_snapshot_survives_overflow_delete_and_page_reuse)
               LOAD_CONST               8 (())
               STORE_NAME              11 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              12 (__classdictcell__)
               LOAD_CONST               9 (None)
               RETURN_VALUE

Disassembly of <code object test_directory_fields_and_invalid_links at 0x4c51ff0, file "tests/test_table.py", line 19>:
  19           RESUME                   0

  20           LOAD_GLOBAL              1 (directory_page + NULL)
               LOAD_SMALL_INT           1
               LOAD_GLOBAL              2 (ROOT)
               CALL                     2
               STORE_FAST               1 (page)

  21           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR                5 (assertEqual + NULL|self)
               LOAD_GLOBAL              7 (directory_fields + NULL)
               LOAD_FAST_BORROW         1 (page)
               LOAD_SMALL_INT           1
               LOAD_GLOBAL              2 (ROOT)
               LOAD_SMALL_INT           3
               CALL                     4
               LOAD_GLOBAL              8 (END)
               LOAD_GLOBAL              8 (END)
               LOAD_SMALL_INT           0
               BUILD_TUPLE              3
               CALL                     2
               POP_TOP

  22           LOAD_GLOBAL             10 (DIRECTORY)
               LOAD_ATTR               12 (pack_into)
               PUSH_NULL
               LOAD_FAST_BORROW         1 (page)
               LOAD_SMALL_INT           0
               LOAD_SMALL_INT           1
               LOAD_SMALL_INT           0
               LOAD_GLOBAL              2 (ROOT)
               LOAD_SMALL_INT           1
               LOAD_GLOBAL              8 (END)
               LOAD_SMALL_INT           0
               CALL                     8
               POP_TOP

  23           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               15 (assertRaises + NULL|self)
               LOAD_GLOBAL             16 (ValueError)
               CALL                     1
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     POP_TOP

  24           LOAD_GLOBAL              7 (directory_fields + NULL)
               LOAD_FAST_BORROW         1 (page)
               LOAD_SMALL_INT           1
               LOAD_GLOBAL              2 (ROOT)
               LOAD_SMALL_INT           3
               CALL                     4
               POP_TOP

  23   L2:     LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               CALL                     3
               POP_TOP
               LOAD_CONST               1 (None)
               RETURN_VALUE
       L3:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L4)
               NOT_TAKEN
               RERAISE                  2
       L4:     POP_TOP
       L5:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L6:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [2] lasti
  L3 to L5 -> L6 [4] lasti

Disassembly of <code object test_free_space_map_tracks_exact_fit_and_new_page at 0x4b9cd80, file "tests/test_table.py", line 26>:
  26            RESUME                   0

  27            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  28            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  29            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  30            LOAD_GLOBAL              8 (Heap)
                LOAD_ATTR               10 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (tx)
                CALL                     1
                STORE_FAST               4 (heap)

  31            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               15 (_store_entry + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_CONST               4 (b'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')
                CALL                     2
                LOAD_CONST               5 ((1, 0))
                CALL                     2
                POP_TOP

  32            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               15 (_store_entry + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_CONST               1 (b'bb')
                CALL                     2
                LOAD_CONST               6 ((2, 0))
                CALL                     2
                POP_TOP

  33            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               15 (_store_entry + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_CONST               2 (b'c')
                CALL                     2
                LOAD_CONST               7 ((1, 1))
                CALL                     2
                POP_TOP

  29    L3:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  27    L4:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  29    L5:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L6)
                NOT_TAKEN
                RERAISE                  2
        L6:     POP_TOP
        L7:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 26 (to L4)

  --    L8:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  27    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L9 [2] lasti
  L2 to L3 -> L5 [4] lasti
  L3 to L4 -> L9 [2] lasti
  L5 to L7 -> L8 [6] lasti
  L7 to L9 -> L9 [2] lasti
  L9 to L11 -> L12 [4] lasti

Disassembly of <code object test_inline_rows_survive_abort_and_reopen at 0x4bf63c0, file "tests/test_table.py", line 35>:
  35            RESUME                   0

  36            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  37            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  38            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  39            LOAD_GLOBAL              8 (Heap)
                LOAD_ATTR               10 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (tx)
                CALL                     1
                STORE_FAST               4 (heap)

  40            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               12 (root)
                STORE_FAST               5 (root)

  41            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               15 (append + NULL|self)
                LOAD_CONST               1 (b'\x00OVF1')
                CALL                     1
                STORE_FAST               6 (rid)

  42            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (list + NULL)
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               21 (scan + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_FAST_BORROW         6 (rid)
                LOAD_CONST               1 (b'\x00OVF1')
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     2
                POP_TOP

  38    L3:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  43    L4:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               23 (assertRaises + NULL|self)
                LOAD_GLOBAL             24 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP
                LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     STORE_FAST               3 (tx)

  44            LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST_BORROW         3 (tx)
                LOAD_FAST_CHECK          5 (root)
                CALL                     2
                LOAD_ATTR               15 (append + NULL|self)
                LOAD_CONST               3 (b'lost')
                CALL                     1
                POP_TOP

  45            LOAD_GLOBAL             25 (ValueError + NULL)
                LOAD_CONST               4 ('abort')
                CALL                     1
                RAISE_VARARGS            1

  38    L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 109 (to L4)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  43   L11:     PUSH_EXC_INFO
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
                JUMP_FORWARD             3 (to L15)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  43   L15:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L20)
       L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L20)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  46   L20:     LOAD_FAST                2 (db)
                LOAD_ATTR               27 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L21:     STORE_FAST               7 (view)

  47            LOAD_FAST                0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (list + NULL)
                LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST                7 (view)
                LOAD_FAST_CHECK          5 (root)
                CALL                     2
                LOAD_ATTR               21 (scan + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_FAST_CHECK          6 (rid)
                LOAD_CONST               1 (b'\x00OVF1')
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     2
                POP_TOP

  46   L22:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L27)
       L23:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L24)
                NOT_TAKEN
                RERAISE                  2
       L24:     POP_TOP
       L25:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L27)

  --   L26:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  36   L27:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE
       L28:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L29)
                NOT_TAKEN
                RERAISE                  2
       L29:     POP_TOP
       L30:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L31:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L28 [2] lasti
  L2 to L3 -> L7 [4] lasti
  L3 to L5 -> L28 [2] lasti
  L5 to L6 -> L16 [4] lasti
  L6 to L7 -> L11 [6] lasti
  L7 to L9 -> L10 [6] lasti
  L9 to L11 -> L28 [2] lasti
  L11 to L13 -> L14 [8] lasti
  L13 to L15 -> L16 [4] lasti
  L15 to L16 -> L28 [2] lasti
  L16 to L18 -> L19 [6] lasti
  L18 to L21 -> L28 [2] lasti
  L21 to L22 -> L23 [4] lasti
  L22 to L23 -> L28 [2] lasti
  L23 to L25 -> L26 [6] lasti
  L25 to L27 -> L28 [2] lasti
  L28 to L30 -> L31 [4] lasti

Disassembly of <code object test_overflow_snapshot_reopens_with_exact_binary_payload at 0x4c4dfa0, file "tests/test_table.py", line 49>:
  49            RESUME                   0

  50            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  51            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  52            LOAD_GLOBAL              7 (bytes + NULL)
                LOAD_GLOBAL              9 (range + NULL)
                LOAD_CONST               1 (256)
                CALL                     1
                CALL                     1
                LOAD_SMALL_INT          40
                BINARY_OP                5 (*)
                STORE_FAST               3 (data)

  53            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               11 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               4 (tx)

  54            LOAD_GLOBAL             12 (Heap)
                LOAD_ATTR               14 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         4 (tx)
                CALL                     1
                STORE_FAST               5 (heap)

  55            LOAD_FAST_BORROW         5 (heap)
                LOAD_ATTR               17 (append + NULL|self)
                LOAD_FAST_BORROW         3 (data)
                CALL                     1
                STORE_FAST               6 (rid)

  56            LOAD_FAST_BORROW         5 (heap)
                LOAD_ATTR               18 (root)
                STORE_FAST               7 (root)

  53    L3:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  57    L4:     LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               21 (checkpoint + NULL|self)
                CALL                     0
                POP_TOP

  58            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               23 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               8 (view)

  59            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (assertEqual + NULL|self)
                LOAD_GLOBAL             27 (list + NULL)
                LOAD_GLOBAL             13 (Heap + NULL)
                LOAD_FAST_BORROW         8 (view)
                LOAD_FAST_CHECK          7 (root)
                CALL                     2
                LOAD_ATTR               29 (scan + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_FAST_CHECK          6 (rid)
                LOAD_FAST_BORROW         3 (data)
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     2
                POP_TOP

  58    L6:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  50    L7:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  53    L8:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L9)
                NOT_TAKEN
                RERAISE                  2
        L9:     POP_TOP
       L10:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 129 (to L4)

  --   L11:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  58   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 45 (to L7)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  50   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L16 [2] lasti
  L2 to L3 -> L8 [4] lasti
  L3 to L5 -> L16 [2] lasti
  L5 to L6 -> L12 [4] lasti
  L6 to L7 -> L16 [2] lasti
  L8 to L10 -> L11 [6] lasti
  L10 to L12 -> L16 [2] lasti
  L12 to L14 -> L15 [6] lasti
  L14 to L16 -> L16 [2] lasti
  L16 to L18 -> L19 [4] lasti

Disassembly of <code object test_released_overflow_page_is_reallocated at 0x4cfc890, file "tests/test_table.py", line 61>:
  61            RESUME                   0

  62            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  63            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  64            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  65            LOAD_GLOBAL              8 (Heap)
                LOAD_ATTR               10 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (tx)
                CALL                     1
                STORE_FAST               4 (heap)

  66            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               13 (_reserve_chunk + NULL|self)
                CALL                     0
                STORE_FAST               5 (number)

  67            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               15 (_release_chunk + NULL|self)
                LOAD_FAST_BORROW         5 (number)
                CALL                     1
                POP_TOP

  68            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               13 (_reserve_chunk + NULL|self)
                CALL                     0
                LOAD_FAST_BORROW         5 (number)
                CALL                     2
                POP_TOP

  69            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         3 (tx)
                LOAD_ATTR               18 (page_count)
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

  64    L3:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP

  62    L4:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  64    L5:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L6)
                NOT_TAKEN
                RERAISE                  2
        L6:     POP_TOP
        L7:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 26 (to L4)

  --    L8:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  62    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L9 [2] lasti
  L2 to L3 -> L5 [4] lasti
  L3 to L4 -> L9 [2] lasti
  L5 to L7 -> L8 [6] lasti
  L7 to L9 -> L9 [2] lasti
  L9 to L11 -> L12 [4] lasti

Disassembly of <code object test_inline_delete_reuses_space_and_keeps_other_rid at 0x4bdd7b0, file "tests/test_table.py", line 71>:
  71            RESUME                   0

  72            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  73            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  74            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               3 (tx)

  75            LOAD_GLOBAL              8 (Heap)
                LOAD_ATTR               10 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (tx)
                CALL                     1
                STORE_FAST               4 (heap)

  76            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               13 (append + NULL|self)
                LOAD_CONST               3 (b'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')
                CALL                     1
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               13 (append + NULL|self)
                LOAD_CONST               1 (b'keep')
                CALL                     1
                STORE_FAST_STORE_FAST  101 (b, a)

  77            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               15 (delete + NULL|self)
                LOAD_FAST_BORROW         5 (a)
                CALL                     1
                POP_TOP

  78            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               13 (append + NULL|self)
                LOAD_CONST               4 (b'cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc')
                CALL                     1
                STORE_FAST               7 (c)

  79            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         5 (a)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         7 (c)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               19 (get + NULL|self)
                LOAD_FAST_BORROW         6 (b)
                CALL                     1
                BUILD_TUPLE              3
                LOAD_FAST_BORROW         6 (b)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_FAST_BORROW         6 (b)
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_CONST               1 (b'keep')
                BUILD_TUPLE              3
                CALL                     2
                POP_TOP

  80            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertRaises + NULL|self)
                LOAD_GLOBAL             22 (KeyError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  81            LOAD_FAST_BORROW         4 (heap)
                LOAD_ATTR               19 (get + NULL|self)
                LOAD_FAST_BORROW         5 (a)
                CALL                     1
                POP_TOP

  80    L4:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  74    L5:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

  72    L6:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  80    L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 34 (to L5)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  74   L11:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 45 (to L6)

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  72   L15:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L16)
                NOT_TAKEN
                RERAISE                  2
       L16:     POP_TOP
       L17:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L18:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L15 [2] lasti
  L2 to L3 -> L11 [4] lasti
  L3 to L4 -> L7 [6] lasti
  L4 to L5 -> L11 [4] lasti
  L5 to L6 -> L15 [2] lasti
  L7 to L9 -> L10 [8] lasti
  L9 to L11 -> L11 [4] lasti
  L11 to L13 -> L14 [6] lasti
  L13 to L15 -> L15 [2] lasti
  L15 to L17 -> L18 [4] lasti

Disassembly of <code object test_old_snapshot_survives_overflow_delete_and_page_reuse at 0x4d000d0, file "tests/test_table.py", line 83>:
  83            RESUME                   0

  84            LOAD_GLOBAL              1 (TemporaryDirectory + NULL)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

  85            LOAD_GLOBAL              3 (Database + NULL)
                LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('db')
                CALL                     2
                CALL                     1
                STORE_FAST               2 (db)

  86            LOAD_CONST               1 (b'a')
                LOAD_CONST               2 (9000)
                BINARY_OP                5 (*)
                LOAD_CONST               3 (b'b')
                LOAD_CONST               2 (9000)
                BINARY_OP                5 (*)
                STORE_FAST_STORE_FAST   67 (replacement, original)

  87            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               5 (tx)

  88            LOAD_GLOBAL              8 (Heap)
                LOAD_ATTR               10 (create)
                PUSH_NULL
                LOAD_FAST_BORROW         5 (tx)
                CALL                     1
                STORE_FAST               6 (heap)

  89            LOAD_FAST_BORROW         6 (heap)
                LOAD_ATTR               12 (root)
                LOAD_FAST_BORROW         6 (heap)
                LOAD_ATTR               15 (append + NULL|self)
                LOAD_FAST_BORROW         3 (original)
                CALL                     1
                STORE_FAST_STORE_FAST  135 (old_rid, root)

  87    L3:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  90    L4:     LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               17 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     STORE_FAST               9 (old)

  91            LOAD_FAST_BORROW         9 (old)
                LOAD_ATTR               18 (page_count)
                STORE_FAST              10 (size)

  92            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                7 (transaction + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     STORE_FAST               5 (tx)

  93            LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST_BORROW         5 (tx)
                LOAD_FAST_CHECK          7 (root)
                CALL                     2
                STORE_FAST               6 (heap)

  94            LOAD_FAST_BORROW         6 (heap)
                LOAD_ATTR               21 (delete + NULL|self)
                LOAD_FAST_CHECK          8 (old_rid)
                CALL                     1
                POP_TOP

  95            LOAD_FAST_BORROW         6 (heap)
                LOAD_ATTR               15 (append + NULL|self)
                LOAD_FAST_BORROW         4 (replacement)
                CALL                     1
                STORE_FAST              11 (new_rid)

  96            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         5 (tx)
                LOAD_ATTR               18 (page_count)
                LOAD_FAST_BORROW        10 (size)
                CALL                     2
                POP_TOP

  92    L7:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  97    L8:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST_BORROW         9 (old)
                LOAD_FAST_CHECK          7 (root)
                CALL                     2
                LOAD_ATTR               25 (get + NULL|self)
                LOAD_FAST_CHECK          8 (old_rid)
                CALL                     1
                LOAD_FAST_BORROW         3 (original)
                CALL                     2
                POP_TOP

  98            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               17 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L9:     STORE_FAST              12 (new)

  99            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_GLOBAL             27 (list + NULL)
                LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 199 (new, root)
                CALL                     2
                LOAD_ATTR               29 (scan + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_FAST_CHECK         11 (new_rid)
                LOAD_FAST_BORROW         4 (replacement)
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     2
                POP_TOP

  98   L10:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  90   L11:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

 100   L12:     LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               31 (checkpoint + NULL|self)
                CALL                     0
                POP_TOP

 101            LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               17 (snapshot + NULL|self)
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L13:     STORE_FAST              13 (reopened)

 102            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_GLOBAL              9 (Heap + NULL)
                LOAD_FAST_BORROW        13 (reopened)
                LOAD_FAST_CHECK          7 (root)
                CALL                     2
                LOAD_ATTR               25 (get + NULL|self)
                LOAD_FAST_CHECK         11 (new_rid)
                CALL                     1
                LOAD_FAST_BORROW         4 (replacement)
                CALL                     2
                POP_TOP

 101   L14:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  84   L15:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE

  87   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 400 (to L4)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  92   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 276 (to L8)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  98   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 166 (to L11)

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  90   L28:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L29)
                NOT_TAKEN
                RERAISE                  2
       L29:     POP_TOP
       L30:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 177 (to L12)

  --   L31:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 101   L32:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L33)
                NOT_TAKEN
                RERAISE                  2
       L33:     POP_TOP
       L34:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 104 (to L15)

  --   L35:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  84   L36:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L37)
                NOT_TAKEN
                RERAISE                  2
       L37:     POP_TOP
       L38:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE

  --   L39:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L36 [2] lasti
  L2 to L3 -> L16 [4] lasti
  L3 to L5 -> L36 [2] lasti
  L5 to L6 -> L28 [4] lasti
  L6 to L7 -> L20 [6] lasti
  L7 to L9 -> L28 [4] lasti
  L9 to L10 -> L24 [6] lasti
  L10 to L11 -> L28 [4] lasti
  L11 to L13 -> L36 [2] lasti
  L13 to L14 -> L32 [4] lasti
  L14 to L15 -> L36 [2] lasti
  L16 to L18 -> L19 [6] lasti
  L18 to L20 -> L36 [2] lasti
  L20 to L22 -> L23 [8] lasti
  L22 to L24 -> L28 [4] lasti
  L24 to L26 -> L27 [8] lasti
  L26 to L28 -> L28 [4] lasti
  L28 to L30 -> L31 [6] lasti
  L30 to L32 -> L36 [2] lasti
  L32 to L34 -> L35 [6] lasti
  L34 to L36 -> L36 [2] lasti
  L36 to L38 -> L39 [4] lasti

```

### tests/test_text.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (math)
              STORE_NAME               0 (math)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (unittest)
              STORE_NAME               1 (unittest)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('bm25', 'inverse_frequency', 'tokens'))
              IMPORT_NAME              2 (pydb_vm.index.bm25)
              IMPORT_FROM              3 (bm25)
              STORE_NAME               3 (bm25)
              IMPORT_FROM              4 (inverse_frequency)
              STORE_NAME               4 (inverse_frequency)
              IMPORT_FROM              5 (tokens)
              STORE_NAME               5 (tokens)
              POP_TOP

  7           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               3 (<code object TextTests at 0x7db29e04ed30, file "tests/test_text.py", line 7>)
              MAKE_FUNCTION
              LOAD_CONST               4 ('TextTests')
              LOAD_NAME                1 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               7 (TextTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object TextTests at 0x7db29e04ed30, file "tests/test_text.py", line 7>:
  --           MAKE_CELL                0 (__classdict__)

   7           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('TextTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT           7
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

   8           LOAD_CONST               1 (<code object test_unicode_and_repeated_terms at 0x7db29d78bc90, file "tests/test_text.py", line 8>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_unicode_and_repeated_terms)

  12           LOAD_CONST               2 (<code object test_hand_computed_weight at 0x7db29d70aa30, file "tests/test_text.py", line 12>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_hand_computed_weight)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_unicode_and_repeated_terms at 0x7db29d78bc90, file "tests/test_text.py", line 8>:
  8           RESUME                   0

  9           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                1 (assertEqual + NULL|self)
              LOAD_GLOBAL              3 (list + NULL)
              LOAD_GLOBAL              5 (tokens + NULL)
              LOAD_CONST               0 ('STRASSE/Straße β_2\n')
              CALL                     1
              CALL                     1
              BUILD_LIST               0
              LOAD_CONST               3 (('strasse', 'strasse', 'β', '2'))
              LIST_EXTEND              1
              CALL                     2
              POP_TOP

 10           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                1 (assertEqual + NULL|self)
              LOAD_GLOBAL              3 (list + NULL)
              LOAD_GLOBAL              5 (tokens + NULL)
              LOAD_CONST               1 ('...')
              CALL                     1
              CALL                     1
              BUILD_LIST               0
              CALL                     2
              POP_TOP
              LOAD_CONST               2 (None)
              RETURN_VALUE

Disassembly of <code object test_hand_computed_weight at 0x7db29d70aa30, file "tests/test_text.py", line 12>:
 12           RESUME                   0

 13           LOAD_GLOBAL              1 (inverse_frequency + NULL)
              LOAD_SMALL_INT           3
              LOAD_SMALL_INT           2
              CALL                     2
              STORE_FAST               1 (idf)

 14           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertAlmostEqual + NULL|self)
              LOAD_FAST_BORROW         1 (idf)
              LOAD_GLOBAL              4 (math)
              LOAD_ATTR                6 (log)
              PUSH_NULL
              LOAD_CONST               1 (1.6)
              CALL                     1
              CALL                     2
              POP_TOP

 15           LOAD_FAST_BORROW         0 (self)
              LOAD_ATTR                3 (assertAlmostEqual + NULL|self)
              LOAD_GLOBAL              9 (bm25 + NULL)
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           2
              LOAD_SMALL_INT           2
              LOAD_FAST_BORROW         1 (idf)
              CALL                     4
              LOAD_GLOBAL              4 (math)
              LOAD_ATTR                6 (log)
              PUSH_NULL
              LOAD_CONST               1 (1.6)
              CALL                     1
              LOAD_CONST               2 (4.4)
              BINARY_OP                5 (*)
              LOAD_CONST               3 (3.2)
              BINARY_OP               11 (/)
              CALL                     2
              POP_TOP
              LOAD_CONST               4 (None)
              RETURN_VALUE

```

### tests/test_wal.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (os)
              STORE_NAME               0 (os)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              1 (tempfile)
              STORE_NAME               1 (tempfile)

  3           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              2 (unittest)
              STORE_NAME               2 (unittest)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('patch',))
              IMPORT_NAME              3 (unittest.mock)
              IMPORT_FROM              4 (patch)
              STORE_NAME               4 (patch)
              POP_TOP

  5           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('Path',))
              IMPORT_NAME              5 (pathlib)
              IMPORT_FROM              6 (Path)
              STORE_NAME               6 (Path)
              POP_TOP

  7           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('empty_page',))
              IMPORT_NAME              7 (pydb_vm.io_layer.page)
              IMPORT_FROM              8 (empty_page)
              STORE_NAME               8 (empty_page)
              POP_TOP

  8           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('COMMIT', 'IMAGE', 'decode_frame', 'frame', 'read_frame_at'))
              IMPORT_NAME              9 (pydb_vm.io_layer.wal)
              IMPORT_FROM             10 (COMMIT)
              STORE_NAME              10 (COMMIT)
              IMPORT_FROM             11 (IMAGE)
              STORE_NAME              11 (IMAGE)
              IMPORT_FROM             12 (decode_frame)
              STORE_NAME              12 (decode_frame)
              IMPORT_FROM             13 (frame)
              STORE_NAME              13 (frame)
              IMPORT_FROM             14 (read_frame_at)
              STORE_NAME              14 (read_frame_at)
              POP_TOP

  9           LOAD_SMALL_INT           0
              LOAD_CONST               6 (('committed_transactions',))
              IMPORT_NAME              9 (pydb_vm.io_layer.wal)
              IMPORT_FROM             15 (committed_transactions)
              STORE_NAME              15 (committed_transactions)
              POP_TOP

 10           LOAD_SMALL_INT           0
              LOAD_CONST               7 (('WalWriter', '_pwrite_all', 'checkpoint', 'open_wal', 'replay'))
              IMPORT_NAME              9 (pydb_vm.io_layer.wal)
              IMPORT_FROM             16 (WalWriter)
              STORE_NAME              16 (WalWriter)
              IMPORT_FROM             17 (_pwrite_all)
              STORE_NAME              17 (_pwrite_all)
              IMPORT_FROM             18 (checkpoint)
              STORE_NAME              18 (checkpoint)
              IMPORT_FROM             19 (open_wal)
              STORE_NAME              19 (open_wal)
              IMPORT_FROM             20 (replay)
              STORE_NAME              20 (replay)
              POP_TOP

 13           LOAD_CONST               8 (<code object page_image at 0x7db29d7fd6b0, file "tests/test_wal.py", line 13>)
              MAKE_FUNCTION
              STORE_NAME              21 (page_image)

 19           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               9 (<code object FrameTests at 0x7db29e04ed30, file "tests/test_wal.py", line 19>)
              MAKE_FUNCTION
              LOAD_CONST              10 ('FrameTests')
              LOAD_NAME                2 (unittest)
              LOAD_ATTR               44 (TestCase)
              CALL                     3
              STORE_NAME              23 (FrameTests)

 33           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              11 (<code object PositionalReadTests at 0x7db29d7ea230, file "tests/test_wal.py", line 33>)
              MAKE_FUNCTION
              LOAD_CONST              12 ('PositionalReadTests')
              LOAD_NAME                2 (unittest)
              LOAD_ATTR               44 (TestCase)
              CALL                     3
              STORE_NAME              24 (PositionalReadTests)

 49           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              13 (<code object TransactionTests at 0x7db29d7eb430, file "tests/test_wal.py", line 49>)
              MAKE_FUNCTION
              LOAD_CONST              14 ('TransactionTests')
              LOAD_NAME                2 (unittest)
              LOAD_ATTR               44 (TestCase)
              CALL                     3
              STORE_NAME              25 (TransactionTests)

 67           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              15 (<code object WalWriterTests at 0x7db29d736bc0, file "tests/test_wal.py", line 67>)
              MAKE_FUNCTION
              LOAD_CONST              16 ('WalWriterTests')
              LOAD_NAME                2 (unittest)
              LOAD_ATTR               44 (TestCase)
              CALL                     3
              STORE_NAME              26 (WalWriterTests)

104           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              17 (<code object ReplayTests at 0x7db29d7ea530, file "tests/test_wal.py", line 104>)
              MAKE_FUNCTION
              LOAD_CONST              18 ('ReplayTests')
              LOAD_NAME                2 (unittest)
              LOAD_ATTR               44 (TestCase)
              CALL                     3
              STORE_NAME              27 (ReplayTests)

132           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              19 (<code object OpenWalTests at 0x7db29d7eb230, file "tests/test_wal.py", line 132>)
              MAKE_FUNCTION
              LOAD_CONST              20 ('OpenWalTests')
              LOAD_NAME                2 (unittest)
              LOAD_ATTR               44 (TestCase)
              CALL                     3
              STORE_NAME              28 (OpenWalTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object page_image at 0x7db29d7fd6b0, file "tests/test_wal.py", line 13>:
 13           RESUME                   0

 14           LOAD_GLOBAL              1 (empty_page + NULL)
              LOAD_FAST_BORROW         1 (page_id)
              CALL                     1
              STORE_FAST               2 (page)

 15           LOAD_FAST_BORROW         0 (lsn)
              LOAD_ATTR                3 (to_bytes + NULL|self)
              LOAD_SMALL_INT           8
              LOAD_CONST               1 ('little')
              CALL                     2
              LOAD_FAST_BORROW         2 (page)
              LOAD_CONST               2 (slice(4, 12, None))
              STORE_SUBSCR

 16           LOAD_GLOBAL              5 (frame + NULL)
              LOAD_GLOBAL              6 (IMAGE)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (lsn, page_id)
              LOAD_FAST_BORROW         2 (page)
              CALL                     4
              RETURN_VALUE

Disassembly of <code object FrameTests at 0x7db29e04ed30, file "tests/test_wal.py", line 19>:
  --           MAKE_CELL                0 (__classdict__)

  19           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('FrameTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          19
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  20           LOAD_CONST               1 (<code object test_page_and_commit_frames at 0x4b9a040, file "tests/test_wal.py", line 20>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_page_and_commit_frames)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_page_and_commit_frames at 0x4b9a040, file "tests/test_wal.py", line 20>:
  20            RESUME                   0

  21            LOAD_GLOBAL              0 (IMAGE)
                LOAD_SMALL_INT           7
                LOAD_SMALL_INT           3
                LOAD_GLOBAL              3 (bytes + NULL)
                LOAD_CONST               1 (4096)
                CALL                     1
                BUILD_TUPLE              4
                LOAD_GLOBAL              4 (COMMIT)
                LOAD_SMALL_INT           7
                LOAD_SMALL_INT           1
                LOAD_CONST               2 (b'')
                BUILD_TUPLE              4
                BUILD_TUPLE              2
                GET_ITER
        L1:     FOR_ITER               147 (to L6)
                STORE_FAST               1 (fields)

  22            LOAD_GLOBAL              7 (frame + NULL)
                LOAD_FAST_BORROW         1 (fields)
                PUSH_NULL
                CALL_FUNCTION_EX
                STORE_FAST               2 (encoded)

  23            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                9 (assertEqual + NULL|self)
                LOAD_GLOBAL             11 (decode_frame + NULL)
                LOAD_FAST_BORROW         2 (encoded)
                CALL                     1
                LOAD_FAST_BORROW         1 (fields)
                CALL                     2
                POP_TOP

  24            LOAD_SMALL_INT           0
                LOAD_SMALL_INT           4
                LOAD_GLOBAL             13 (len + NULL)
                LOAD_FAST_BORROW         2 (encoded)
                CALL                     1
                LOAD_SMALL_INT           1
                BINARY_OP               10 (-)
                BUILD_TUPLE              3
                GET_ITER
        L2:     FOR_ITER                83 (to L5)
                STORE_FAST               3 (index)

  25            LOAD_GLOBAL             15 (bytearray + NULL)
                LOAD_FAST_BORROW         2 (encoded)
                CALL                     1
                STORE_FAST               4 (broken)

  26            LOAD_FAST_BORROW_LOAD_FAST_BORROW 67 (broken, index)
                COPY                     2
                COPY                     2
                BINARY_OP               26 ([])
                LOAD_SMALL_INT           1
                BINARY_OP               25 (^=)
                SWAP                     3
                SWAP                     2
                STORE_SUBSCR

  27            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertRaises + NULL|self)
                LOAD_GLOBAL             18 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  28            LOAD_GLOBAL             11 (decode_frame + NULL)
                LOAD_FAST_BORROW         4 (broken)
                CALL                     1
                POP_TOP

  27    L4:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD           85 (to L2)

  24    L5:     END_FOR
                POP_ITER
                JUMP_BACKWARD          149 (to L1)

  21    L6:     END_FOR
                POP_ITER

  29            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertRaises + NULL|self)
                LOAD_GLOBAL             18 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     POP_TOP

  30            LOAD_GLOBAL              7 (frame + NULL)
                LOAD_GLOBAL              0 (IMAGE)
                LOAD_SMALL_INT           1
                LOAD_SMALL_INT           0
                LOAD_CONST               4 (b'short')
                CALL                     4
                POP_TOP

  29    L8:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  27    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD          166 (to L2)

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  29   L13:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L14)
                NOT_TAKEN
                RERAISE                  2
       L14:     POP_TOP
       L15:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L3 to L4 -> L9 [4] lasti
  L7 to L8 -> L13 [2] lasti
  L9 to L11 -> L12 [6] lasti
  L13 to L15 -> L16 [4] lasti

Disassembly of <code object PositionalReadTests at 0x7db29d7ea230, file "tests/test_wal.py", line 33>:
  --           MAKE_CELL                0 (__classdict__)

  33           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('PositionalReadTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          33
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  34           LOAD_CONST               1 (<code object test_complete_damaged_and_torn_frames at 0x4c71590, file "tests/test_wal.py", line 34>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_complete_damaged_and_torn_frames)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_complete_damaged_and_torn_frames at 0x4c71590, file "tests/test_wal.py", line 34>:
  34            RESUME                   0

  35            LOAD_GLOBAL              1 (frame + NULL)
                LOAD_GLOBAL              2 (IMAGE)
                LOAD_SMALL_INT           3
                LOAD_SMALL_INT           0
                LOAD_GLOBAL              5 (bytes + NULL)
                LOAD_CONST               1 (4096)
                CALL                     1
                CALL                     4
                STORE_FAST               1 (raw)

  36            LOAD_GLOBAL              6 (tempfile)
                LOAD_ATTR                8 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               2 (file)

  37            LOAD_FAST_BORROW         2 (file)
                LOAD_ATTR               11 (fileno + NULL|self)
                CALL                     0
                STORE_FAST               3 (fd)

  38            LOAD_GLOBAL             12 (os)
                LOAD_ATTR               14 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 49 (fd, raw)
                LOAD_SMALL_INT           0
                CALL                     3
                POP_TOP

  39            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (read_frame_at + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_GLOBAL             21 (decode_frame + NULL)
                LOAD_FAST_BORROW         1 (raw)
                CALL                     1
                LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW         1 (raw)
                CALL                     1
                BUILD_TUPLE              2
                CALL                     2
                POP_TOP

  40            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             12 (os)
                LOAD_ATTR               24 (lseek)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (fd)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             12 (os)
                LOAD_ATTR               26 (SEEK_CUR)
                CALL                     3
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

  41            LOAD_GLOBAL             12 (os)
                LOAD_ATTR               14 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (fd)
                LOAD_CONST               2 (b'!')
                LOAD_SMALL_INT          20
                CALL                     3
                POP_TOP

  42            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               29 (assertRaises + NULL|self)
                LOAD_GLOBAL             30 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  43            LOAD_GLOBAL             19 (read_frame_at + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                POP_TOP

  42    L3:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  44    L4:     LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW         1 (raw)
                CALL                     1
                LOAD_SMALL_INT           1
                BINARY_OP               10 (-)
                LOAD_SMALL_INT          16
                LOAD_SMALL_INT          15
                LOAD_SMALL_INT           0
                BUILD_TUPLE              4
                GET_ITER
        L5:     FOR_ITER                52 (to L6)
                STORE_FAST               4 (size)

  45            LOAD_GLOBAL             12 (os)
                LOAD_ATTR               32 (ftruncate)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 52 (fd, size)
                CALL                     2
                POP_TOP

  46            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               35 (assertIsNone + NULL|self)
                LOAD_GLOBAL             19 (read_frame_at + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                CALL                     1
                POP_TOP
                JUMP_BACKWARD           54 (to L5)

  44    L6:     END_FOR
                POP_ITER

  36    L7:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  42    L8:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L9)
                NOT_TAKEN
                RERAISE                  2
        L9:     POP_TOP
       L10:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 104 (to L4)

  --   L11:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  36   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L12 [2] lasti
  L2 to L3 -> L8 [4] lasti
  L3 to L7 -> L12 [2] lasti
  L8 to L10 -> L11 [6] lasti
  L10 to L12 -> L12 [2] lasti
  L12 to L14 -> L15 [4] lasti

Disassembly of <code object TransactionTests at 0x7db29d7eb430, file "tests/test_wal.py", line 49>:
  --           MAKE_CELL                0 (__classdict__)

  49           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('TransactionTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          49
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  50           LOAD_CONST               1 (<code object test_only_complete_groups_are_visible at 0x4c4e300, file "tests/test_wal.py", line 50>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_only_complete_groups_are_visible)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_only_complete_groups_are_visible at 0x4c4e300, file "tests/test_wal.py", line 50>:
  50            RESUME                   0

  51            LOAD_GLOBAL              1 (page_image + NULL)
                LOAD_SMALL_INT           1
                LOAD_SMALL_INT           0
                CALL                     2
                LOAD_GLOBAL              3 (frame + NULL)
                LOAD_GLOBAL              4 (COMMIT)
                LOAD_SMALL_INT           2
                LOAD_SMALL_INT           1
                CALL                     3
                BINARY_OP                0 (+)
                STORE_FAST               1 (first)

  52            LOAD_GLOBAL              1 (page_image + NULL)
                LOAD_SMALL_INT           3
                LOAD_SMALL_INT           2
                CALL                     2
                STORE_FAST               2 (second)

  53            LOAD_GLOBAL              3 (frame + NULL)
                LOAD_GLOBAL              4 (COMMIT)
                LOAD_SMALL_INT           4
                LOAD_SMALL_INT           1
                CALL                     3
                STORE_FAST               3 (commit)

  54            LOAD_GLOBAL              6 (tempfile)
                LOAD_ATTR                8 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               4 (file)

  55            LOAD_FAST_BORROW         4 (file)
                LOAD_ATTR               11 (fileno + NULL|self)
                CALL                     0
                STORE_FAST               5 (fd)

  56            LOAD_GLOBAL             12 (os)
                LOAD_ATTR               14 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 81 (fd, first)
                LOAD_FAST_BORROW         2 (second)
                BINARY_OP                0 (+)
                LOAD_FAST_BORROW         3 (commit)
                LOAD_CONST               1 (None)
                LOAD_CONST               2 (-1)
                BINARY_SLICE
                BINARY_OP                0 (+)
                LOAD_SMALL_INT           0
                CALL                     3
                POP_TOP

  57            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (list + NULL)
                LOAD_GLOBAL             21 (committed_transactions + NULL)
                LOAD_FAST_BORROW         5 (fd)
                CALL                     1
                CALL                     1
                LOAD_SMALL_INT           2
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW         1 (first)
                CALL                     1
                BUILD_TUPLE              3
                BUILD_LIST               1
                CALL                     2
                POP_TOP

  58            LOAD_GLOBAL             12 (os)
                LOAD_ATTR               14 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 83 (fd, commit)
                LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (first, second)
                BINARY_OP                0 (+)
                CALL                     1
                CALL                     3
                POP_TOP

  59            LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (first, second)
                BINARY_OP                0 (+)
                LOAD_FAST_BORROW         3 (commit)
                BINARY_OP                0 (+)
                CALL                     1
                STORE_FAST               6 (end)

  60            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             19 (list + NULL)
                LOAD_GLOBAL             21 (committed_transactions + NULL)
                LOAD_FAST_BORROW         5 (fd)
                CALL                     1
                CALL                     1
                LOAD_CONST               2 (-1)
                BINARY_OP               26 ([])
                LOAD_SMALL_INT           4
                LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW         1 (first)
                CALL                     1
                LOAD_FAST_BORROW         6 (end)
                BUILD_TUPLE              3
                CALL                     2
                POP_TOP

  61            LOAD_GLOBAL              3 (frame + NULL)
                LOAD_GLOBAL              4 (COMMIT)
                LOAD_SMALL_INT           3
                LOAD_SMALL_INT           1
                CALL                     3
                LOAD_GLOBAL              3 (frame + NULL)
                LOAD_GLOBAL              4 (COMMIT)
                LOAD_SMALL_INT           4
                LOAD_SMALL_INT           9
                CALL                     3
                BUILD_TUPLE              2
                GET_ITER
        L2:     FOR_ITER                99 (to L5)
                STORE_FAST               7 (bad_commit)

  62            LOAD_GLOBAL             12 (os)
                LOAD_ATTR               14 (pwrite)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 87 (fd, bad_commit)
                LOAD_GLOBAL             23 (len + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 18 (first, second)
                BINARY_OP                0 (+)
                CALL                     1
                CALL                     3
                POP_TOP

  63            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (assertRaises + NULL|self)
                LOAD_GLOBAL             26 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     POP_TOP

  64            LOAD_GLOBAL             19 (list + NULL)
                LOAD_GLOBAL             21 (committed_transactions + NULL)
                LOAD_FAST_BORROW         5 (fd)
                CALL                     1
                CALL                     1
                POP_TOP

  63    L4:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                JUMP_BACKWARD          101 (to L2)

  61    L5:     END_FOR
                POP_ITER

  54    L6:     LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                LOAD_CONST               1 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               1 (None)
                RETURN_VALUE

  63    L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD          130 (to L2)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  54   L11:     PUSH_EXC_INFO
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
                LOAD_CONST               1 (None)
                RETURN_VALUE

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L3 -> L11 [2] lasti
  L3 to L4 -> L7 [5] lasti
  L4 to L6 -> L11 [2] lasti
  L7 to L9 -> L10 [7] lasti
  L9 to L11 -> L11 [2] lasti
  L11 to L13 -> L14 [4] lasti

Disassembly of <code object WalWriterTests at 0x7db29d736bc0, file "tests/test_wal.py", line 67>:
  --           MAKE_CELL                0 (__classdict__)

  67           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('WalWriterTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          67
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  68           LOAD_CONST               1 (<code object test_discards_uncommitted_suffix_before_reuse at 0x4cfc890, file "tests/test_wal.py", line 68>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_discards_uncommitted_suffix_before_reuse)

  77           LOAD_CONST               2 (<code object test_retries_short_writes at 0x4c61f30, file "tests/test_wal.py", line 77>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_retries_short_writes)

  84           LOAD_CONST               3 (<code object test_commit_syncs_and_stamps_copies at 0x4d210b0, file "tests/test_wal.py", line 84>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_commit_syncs_and_stamps_copies)
               LOAD_CONST               4 (())
               STORE_NAME               7 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               8 (__classdictcell__)
               LOAD_CONST               5 (None)
               RETURN_VALUE

Disassembly of <code object test_discards_uncommitted_suffix_before_reuse at 0x4cfc890, file "tests/test_wal.py", line 68>:
  68           RESUME                   0

  69           LOAD_GLOBAL              1 (frame + NULL)
               LOAD_GLOBAL              2 (COMMIT)
               LOAD_SMALL_INT           8
               LOAD_SMALL_INT           0
               CALL                     3
               STORE_FAST               1 (committed)

  70           LOAD_GLOBAL              4 (tempfile)
               LOAD_ATTR                6 (TemporaryFile)
               PUSH_NULL
               CALL                     0
               COPY                     1
               LOAD_SPECIAL             1 (__exit__)
               SWAP                     2
               SWAP                     3
               LOAD_SPECIAL             0 (__enter__)
               CALL                     0
       L1:     STORE_FAST               2 (file)

  71           LOAD_FAST_BORROW         2 (file)
               LOAD_ATTR                9 (fileno + NULL|self)
               CALL                     0
               STORE_FAST               3 (fd)

  72           LOAD_GLOBAL             11 (_pwrite_all + NULL)
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 49 (fd, committed)
               LOAD_GLOBAL             13 (page_image + NULL)
               LOAD_SMALL_INT           9
               LOAD_SMALL_INT           0
               CALL                     2
               BINARY_OP                0 (+)
               LOAD_SMALL_INT           0
               CALL                     3
               POP_TOP

  73           LOAD_GLOBAL             15 (WalWriter + NULL)
               LOAD_FAST_BORROW         3 (fd)
               CALL                     1
               STORE_FAST               4 (writer)

  74           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_FAST_BORROW         4 (writer)
               LOAD_ATTR               18 (lsn)
               LOAD_FAST_BORROW         4 (writer)
               LOAD_ATTR               20 (end)
               BUILD_TUPLE              2
               LOAD_SMALL_INT           8
               LOAD_GLOBAL             23 (len + NULL)
               LOAD_FAST_BORROW         1 (committed)
               CALL                     1
               BUILD_TUPLE              2
               CALL                     2
               POP_TOP

  75           LOAD_FAST_BORROW         0 (self)
               LOAD_ATTR               17 (assertEqual + NULL|self)
               LOAD_GLOBAL             24 (os)
               LOAD_ATTR               26 (fstat)
               PUSH_NULL
               LOAD_FAST_BORROW         3 (fd)
               CALL                     1
               LOAD_ATTR               28 (st_size)
               LOAD_GLOBAL             23 (len + NULL)
               LOAD_FAST_BORROW         1 (committed)
               CALL                     1
               CALL                     2
               POP_TOP

  70   L2:     LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               LOAD_CONST               1 (None)
               CALL                     3
               POP_TOP
               LOAD_CONST               1 (None)
               RETURN_VALUE
       L3:     PUSH_EXC_INFO
               WITH_EXCEPT_START
               TO_BOOL
               POP_JUMP_IF_TRUE         2 (to L4)
               NOT_TAKEN
               RERAISE                  2
       L4:     POP_TOP
       L5:     POP_EXCEPT
               POP_TOP
               POP_TOP
               POP_TOP
               LOAD_CONST               1 (None)
               RETURN_VALUE

  --   L6:     COPY                     3
               POP_EXCEPT
               RERAISE                  1
ExceptionTable:
  L1 to L2 -> L3 [2] lasti
  L3 to L5 -> L6 [4] lasti

Disassembly of <code object test_retries_short_writes at 0x4c61f30, file "tests/test_wal.py", line 77>:
  --            MAKE_CELL                2 (write)

  77            RESUME                   0

  78            LOAD_GLOBAL              0 (os)
                LOAD_ATTR                2 (pwrite)
                STORE_DEREF              2 (write)

  79            LOAD_GLOBAL              4 (tempfile)
                LOAD_ATTR                6 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (file)

  80            LOAD_GLOBAL              9 (patch + NULL)
                LOAD_CONST               0 ('os.pwrite')
                LOAD_FAST_BORROW         2 (write)
                BUILD_TUPLE              1
                LOAD_CONST               1 (<code object <lambda> at 0x7db29d7eb330, file "tests/test_wal.py", line 80>)
                MAKE_FUNCTION
                SET_FUNCTION_ATTRIBUTE   8 (closure)
                LOAD_CONST               2 (('side_effect',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

  81            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             13 (_pwrite_all + NULL)
                LOAD_FAST_BORROW         1 (file)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                LOAD_CONST               3 (b'data')
                LOAD_SMALL_INT           2
                CALL                     3
                LOAD_SMALL_INT           6
                CALL                     2
                POP_TOP

  80    L3:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  82    L4:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         1 (file)
                LOAD_ATTR               17 (read + NULL|self)
                CALL                     0
                LOAD_CONST               5 (b'\x00\x00data')
                CALL                     2
                POP_TOP

  79    L5:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE

  80    L6:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L7)
                NOT_TAKEN
                RERAISE                  2
        L7:     POP_TOP
        L8:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 58 (to L4)

  --    L9:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  79   L10:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L11)
                NOT_TAKEN
                RERAISE                  2
       L11:     POP_TOP
       L12:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE

  --   L13:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L10 [2] lasti
  L2 to L3 -> L6 [4] lasti
  L3 to L5 -> L10 [2] lasti
  L6 to L8 -> L9 [6] lasti
  L8 to L10 -> L10 [2] lasti
  L10 to L12 -> L13 [4] lasti

Disassembly of <code object <lambda> at 0x7db29d7eb330, file "tests/test_wal.py", line 80>:
  --           COPY_FREE_VARS           1

  80           RESUME                   0
               LOAD_DEREF               3 (write)
               PUSH_NULL
               LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (fd, data)
               LOAD_CONST               0 (slice(None, 2, None))
               BINARY_OP               26 ([])
               LOAD_FAST_BORROW         2 (off)
               CALL                     3
               RETURN_VALUE

Disassembly of <code object test_commit_syncs_and_stamps_copies at 0x4d210b0, file "tests/test_wal.py", line 84>:
  84            RESUME                   0

  85            LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                2 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (file)

  86            LOAD_FAST_BORROW         1 (file)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                STORE_FAST               2 (fd)

  87            LOAD_GLOBAL              7 (WalWriter + NULL)
                LOAD_FAST_BORROW         2 (fd)
                CALL                     1
                STORE_FAST               3 (writer)

  88            LOAD_GLOBAL              9 (empty_page + NULL)
                LOAD_SMALL_INT           3
                CALL                     1
                STORE_FAST               4 (page)

  89            LOAD_GLOBAL             11 (patch + NULL)
                LOAD_CONST               1 ('os.fsync')
                LOAD_GLOBAL             12 (os)
                LOAD_ATTR               14 (fsync)
                LOAD_CONST               2 (('wraps',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               5 (sync)

  90            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         3 (writer)
                LOAD_ATTR               19 (commit + NULL|self)
                LOAD_SMALL_INT           3
                LOAD_FAST_BORROW         4 (page)
                BUILD_TUPLE              2
                LOAD_SMALL_INT           3
                LOAD_FAST_BORROW         4 (page)
                BUILD_TUPLE              2
                BUILD_LIST               2
                CALL                     1
                LOAD_SMALL_INT           3
                CALL                     2
                POP_TOP

  91            LOAD_FAST_BORROW         5 (sync)
                LOAD_ATTR               21 (assert_called_once_with + NULL|self)
                LOAD_FAST_BORROW         2 (fd)
                CALL                     1
                POP_TOP

  89    L3:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  92    L4:     LOAD_GLOBAL             23 (read_frame_at + NULL)
                LOAD_FAST_BORROW         2 (fd)
                LOAD_SMALL_INT           0
                CALL                     2
                UNPACK_SEQUENCE          2
                UNPACK_SEQUENCE          4
                STORE_FAST_STORE_FAST  103 (kind, lsn)
                STORE_FAST_STORE_FAST  137 (number, image)
                STORE_FAST              10 (offset)

  93            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 103 (kind, lsn)
                LOAD_FAST_BORROW         8 (number)
                BUILD_TUPLE              3
                LOAD_GLOBAL             24 (IMAGE)
                LOAD_SMALL_INT           1
                LOAD_SMALL_INT           3
                BUILD_TUPLE              3
                CALL                     2
                POP_TOP

  94            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             26 (int)
                LOAD_ATTR               29 (from_bytes + NULL|self)
                LOAD_FAST_BORROW         9 (image)
                LOAD_CONST               4 (slice(4, 12, None))
                BINARY_OP               26 ([])
                LOAD_CONST               5 ('little')
                CALL                     2
                LOAD_SMALL_INT           1
                CALL                     2
                POP_TOP

  95            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (page)
                LOAD_CONST               4 (slice(4, 12, None))
                BINARY_OP               26 ([])
                LOAD_GLOBAL             31 (bytes + NULL)
                LOAD_SMALL_INT           8
                CALL                     1
                CALL                     2
                POP_TOP

  96            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL             23 (read_frame_at + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 42 (fd, offset)
                CALL                     2
                LOAD_SMALL_INT           0
                BINARY_OP               26 ([])
                LOAD_SMALL_INT           1
                BINARY_OP               26 ([])
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

  97            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               33 (assertRaises + NULL|self)
                LOAD_GLOBAL             34 (ValueError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L5:     POP_TOP

  98            LOAD_FAST_BORROW         3 (writer)
                LOAD_ATTR               19 (commit + NULL|self)
                LOAD_SMALL_INT           3
                LOAD_FAST_BORROW         4 (page)
                BUILD_TUPLE              2
                LOAD_SMALL_INT           4
                LOAD_FAST_BORROW         4 (page)
                BUILD_TUPLE              2
                BUILD_LIST               2
                CALL                     1
                POP_TOP

  97    L6:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

  99    L7:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               33 (assertRaises + NULL|self)
                LOAD_GLOBAL             36 (RuntimeError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     POP_TOP

 100            LOAD_FAST_BORROW         3 (writer)
                LOAD_ATTR               19 (commit + NULL|self)
                BUILD_LIST               0
                CALL                     1
                POP_TOP

  99    L9:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP

 101   L10:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               17 (assertEqual + NULL|self)
                LOAD_GLOBAL              7 (WalWriter + NULL)
                LOAD_FAST_BORROW         2 (fd)
                CALL                     1
                LOAD_ATTR               38 (lsn)
                LOAD_SMALL_INT           3
                CALL                     2
                POP_TOP

  85   L11:     LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                LOAD_CONST               3 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  89   L12:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L13)
                NOT_TAKEN
                RERAISE                  2
       L13:     POP_TOP
       L14:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 345 (to L4)

  --   L15:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  97   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 138 (to L7)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  99   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 102 (to L10)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  85   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               3 (None)
                RETURN_VALUE

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L24 [2] lasti
  L2 to L3 -> L12 [4] lasti
  L3 to L5 -> L24 [2] lasti
  L5 to L6 -> L16 [4] lasti
  L6 to L8 -> L24 [2] lasti
  L8 to L9 -> L20 [4] lasti
  L9 to L11 -> L24 [2] lasti
  L12 to L14 -> L15 [6] lasti
  L14 to L16 -> L24 [2] lasti
  L16 to L18 -> L19 [6] lasti
  L18 to L20 -> L24 [2] lasti
  L20 to L22 -> L23 [6] lasti
  L22 to L24 -> L24 [2] lasti
  L24 to L26 -> L27 [4] lasti

Disassembly of <code object ReplayTests at 0x7db29d7ea530, file "tests/test_wal.py", line 104>:
  --           MAKE_CELL                0 (__classdict__)

 104           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('ReplayTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT         104
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

 105           LOAD_CONST               1 (<code object test_repeated_redo_skips_an_uncommitted_page at 0x4cd5600, file "tests/test_wal.py", line 105>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_repeated_redo_skips_an_uncommitted_page)

 116           LOAD_CONST               2 (<code object test_checkpoint_preserves_lsn_and_durable_pages at 0x4cecef0, file "tests/test_wal.py", line 116>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_checkpoint_preserves_lsn_and_durable_pages)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_repeated_redo_skips_an_uncommitted_page at 0x4cd5600, file "tests/test_wal.py", line 105>:
 105            RESUME                   0

 106            LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                2 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (wal)
                LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                2 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (db)

 107            LOAD_FAST_BORROW         1 (wal)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                STORE_FAST               3 (fd)

 108            LOAD_GLOBAL              7 (WalWriter + NULL)
                LOAD_FAST_BORROW         3 (fd)
                CALL                     1
                STORE_FAST               4 (writer)

 109            LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR                9 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             11 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                LOAD_SMALL_INT           1
                LOAD_GLOBAL             11 (empty_page + NULL)
                LOAD_SMALL_INT           1
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               2
                CALL                     1
                POP_TOP

 110            LOAD_GLOBAL             13 (_pwrite_all + NULL)
                LOAD_FAST_BORROW         3 (fd)
                LOAD_GLOBAL             15 (page_image + NULL)
                LOAD_SMALL_INT           4
                LOAD_SMALL_INT           2
                CALL                     2
                LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               16 (end)
                CALL                     3
                POP_TOP

 111            LOAD_GLOBAL             19 (range + NULL)
                LOAD_SMALL_INT           2
                CALL                     1
                GET_ITER
        L3:     FOR_ITER               176 (to L4)
                STORE_FAST               5 (_)

 112            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertEqual + NULL|self)
                LOAD_GLOBAL             23 (replay + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (fd, db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                LOAD_SMALL_INT           3
                CALL                     2
                POP_TOP

 113            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertEqual + NULL|self)
                LOAD_GLOBAL             24 (os)
                LOAD_ATTR               26 (fstat)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_ATTR               28 (st_size)
                LOAD_CONST               1 (8192)
                CALL                     2
                POP_TOP

 114            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               21 (assertEqual + NULL|self)
                LOAD_GLOBAL             24 (os)
                LOAD_ATTR               30 (pread)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR                5 (fileno + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           8
                LOAD_CONST               2 (4100)
                CALL                     3
                LOAD_SMALL_INT           2
                LOAD_ATTR               33 (to_bytes + NULL|self)
                LOAD_SMALL_INT           8
                LOAD_CONST               3 ('little')
                CALL                     2
                CALL                     2
                POP_TOP
                JUMP_BACKWARD          178 (to L3)

 111    L4:     END_FOR
                POP_ITER

 106    L5:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
        L6:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               4 (None)
                RETURN_VALUE
        L7:     PUSH_EXC_INFO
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
                JUMP_BACKWARD_NO_INTERRUPT 26 (to L6)

  --   L10:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 106   L11:     PUSH_EXC_INFO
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
                LOAD_CONST               4 (None)
                RETURN_VALUE

  --   L14:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L11 [2] lasti
  L2 to L5 -> L7 [4] lasti
  L5 to L6 -> L11 [2] lasti
  L7 to L9 -> L10 [6] lasti
  L9 to L11 -> L11 [2] lasti
  L11 to L13 -> L14 [4] lasti

Disassembly of <code object test_checkpoint_preserves_lsn_and_durable_pages at 0x4cecef0, file "tests/test_wal.py", line 116>:
 116            RESUME                   0

 117            LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                2 (TemporaryDirectory)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)
                LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                4 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     STORE_FAST               2 (db)

 118            LOAD_GLOBAL              7 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('redo')
                CALL                     2
                STORE_FAST               3 (path)

 119            LOAD_FAST_BORROW         3 (path)
                LOAD_ATTR                9 (open + NULL|self)
                LOAD_CONST               1 ('w+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               4 (wal)

 120            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             13 (WalWriter + NULL)
                LOAD_FAST_BORROW         4 (wal)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_ATTR               17 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             19 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

 119    L4:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

 121    L5:     LOAD_GLOBAL             21 (patch + NULL)
                LOAD_CONST               3 ('os.fsync')
                LOAD_GLOBAL             23 (OSError + NULL)
                LOAD_CONST               4 ('sync failed')
                CALL                     1
                LOAD_CONST               5 (('side_effect',))
                CALL_KW                  2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     POP_TOP

 122            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (assertRaises + NULL|self)
                LOAD_GLOBAL             22 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     POP_TOP

 123            LOAD_GLOBAL             27 (checkpoint + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (path, db)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                POP_TOP

 122    L8:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

 121    L9:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

 124   L10:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               29 (assertGreater + NULL|self)
                LOAD_FAST_BORROW         3 (path)
                LOAD_ATTR               31 (stat + NULL|self)
                CALL                     0
                LOAD_ATTR               32 (st_size)
                LOAD_CONST               6 (4096)
                CALL                     2
                POP_TOP

 125            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             27 (checkpoint + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 50 (path, db)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

 126            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         3 (path)
                LOAD_ATTR               35 (read_bytes + NULL|self)
                CALL                     0
                LOAD_GLOBAL             37 (frame + NULL)
                LOAD_GLOBAL             38 (COMMIT)
                LOAD_SMALL_INT           2
                LOAD_SMALL_INT           0
                CALL                     3
                CALL                     2
                POP_TOP

 127            LOAD_FAST_BORROW         3 (path)
                LOAD_ATTR                9 (open + NULL|self)
                LOAD_CONST               7 ('r+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L11:     STORE_FAST               4 (wal)

 128            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             13 (WalWriter + NULL)
                LOAD_FAST_BORROW         4 (wal)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_ATTR               17 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             19 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                LOAD_SMALL_INT           4
                CALL                     2
                POP_TOP

 127   L12:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP

 129   L13:     LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               11 (assertEqual + NULL|self)
                LOAD_GLOBAL             40 (os)
                LOAD_ATTR               42 (pread)
                PUSH_NULL
                LOAD_FAST_BORROW         2 (db)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                LOAD_SMALL_INT           8
                LOAD_SMALL_INT           4
                CALL                     3
                LOAD_SMALL_INT           1
                LOAD_ATTR               45 (to_bytes + NULL|self)
                LOAD_SMALL_INT           8
                LOAD_CONST               8 ('little')
                CALL                     2
                CALL                     2
                POP_TOP

 117   L14:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
       L15:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

 119   L16:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L17)
                NOT_TAKEN
                RERAISE                  2
       L17:     POP_TOP
       L18:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 439 (to L5)

  --   L19:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 122   L20:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L21)
                NOT_TAKEN
                RERAISE                  2
       L21:     POP_TOP
       L22:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 365 (to L9)

  --   L23:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 121   L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 377 (to L10)

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 127   L28:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L29)
                NOT_TAKEN
                RERAISE                  2
       L29:     POP_TOP
       L30:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 164 (to L13)

  --   L31:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 117   L32:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L33)
                NOT_TAKEN
                RERAISE                  2
       L33:     POP_TOP
       L34:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 105 (to L15)

  --   L35:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 117   L36:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L37)
                NOT_TAKEN
                RERAISE                  2
       L37:     POP_TOP
       L38:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L39:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L36 [2] lasti
  L2 to L3 -> L32 [4] lasti
  L3 to L4 -> L16 [6] lasti
  L4 to L6 -> L32 [4] lasti
  L6 to L7 -> L24 [6] lasti
  L7 to L8 -> L20 [8] lasti
  L8 to L9 -> L24 [6] lasti
  L9 to L11 -> L32 [4] lasti
  L11 to L12 -> L28 [6] lasti
  L12 to L14 -> L32 [4] lasti
  L14 to L15 -> L36 [2] lasti
  L16 to L18 -> L19 [8] lasti
  L18 to L20 -> L32 [4] lasti
  L20 to L22 -> L23 [10] lasti
  L22 to L24 -> L24 [6] lasti
  L24 to L26 -> L27 [8] lasti
  L26 to L28 -> L32 [4] lasti
  L28 to L30 -> L31 [8] lasti
  L30 to L32 -> L32 [4] lasti
  L32 to L34 -> L35 [6] lasti
  L34 to L36 -> L36 [2] lasti
  L36 to L38 -> L39 [4] lasti

Disassembly of <code object OpenWalTests at 0x7db29d7eb230, file "tests/test_wal.py", line 132>:
  --           MAKE_CELL                0 (__classdict__)

 132           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('OpenWalTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT         132
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

 133           LOAD_CONST               1 (<code object test_reopens_and_closes_writer_after_exception at 0x4c67fa0, file "tests/test_wal.py", line 133>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_reopens_and_closes_writer_after_exception)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_reopens_and_closes_writer_after_exception at 0x4c67fa0, file "tests/test_wal.py", line 133>:
 133            RESUME                   0

 134            LOAD_GLOBAL              0 (tempfile)
                LOAD_ATTR                2 (TemporaryDirectory)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               1 (directory)

 135            LOAD_GLOBAL              5 (Path + NULL)
                LOAD_FAST_BORROW         1 (directory)
                LOAD_CONST               0 ('redo')
                CALL                     2
                STORE_FAST               2 (path)

 136            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                7 (assertRaisesRegex + NULL|self)
                LOAD_GLOBAL              8 (RuntimeError)
                LOAD_CONST               1 ('caller')
                CALL                     2
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP

 137            LOAD_GLOBAL             11 (open_wal + NULL)
                LOAD_FAST_BORROW         2 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               3 (writer)

 138            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         3 (writer)
                LOAD_ATTR               15 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             17 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                LOAD_SMALL_INT           2
                CALL                     2
                POP_TOP

 139            LOAD_GLOBAL              9 (RuntimeError + NULL)
                LOAD_CONST               1 ('caller')
                CALL                     1
                RAISE_VARARGS            1

 137    L4:     PUSH_EXC_INFO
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
                JUMP_FORWARD             3 (to L8)

  --    L7:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 137    L8:     NOP

 136    L9:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L14)
       L10:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L11)
                NOT_TAKEN
                RERAISE                  2
       L11:     POP_TOP
       L12:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L14)

  --   L13:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 140   L14:     LOAD_FAST                0 (self)
                LOAD_ATTR               19 (assertRaises + NULL|self)
                LOAD_GLOBAL             20 (OSError)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L15:     POP_TOP

 141            LOAD_GLOBAL             22 (os)
                LOAD_ATTR               24 (fstat)
                PUSH_NULL
                LOAD_FAST_CHECK          3 (writer)
                LOAD_ATTR               26 (fd)
                CALL                     1
                POP_TOP

 140   L16:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L21)
       L17:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L18)
                NOT_TAKEN
                RERAISE                  2
       L18:     POP_TOP
       L19:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L21)

  --   L20:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 142   L21:     LOAD_GLOBAL             11 (open_wal + NULL)
                LOAD_FAST                2 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
       L22:     STORE_FAST               3 (writer)

 143            LOAD_FAST                0 (self)
                LOAD_ATTR               13 (assertEqual + NULL|self)
                LOAD_FAST                3 (writer)
                LOAD_ATTR               15 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             17 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                LOAD_SMALL_INT           4
                CALL                     2
                POP_TOP

 142   L23:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                JUMP_FORWARD            19 (to L28)
       L24:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L25)
                NOT_TAKEN
                RERAISE                  2
       L25:     POP_TOP
       L26:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_FORWARD             3 (to L28)

  --   L27:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

 134   L28:     LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                LOAD_CONST               2 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE
       L29:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L30)
                NOT_TAKEN
                RERAISE                  2
       L30:     POP_TOP
       L31:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               2 (None)
                RETURN_VALUE

  --   L32:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L2 -> L29 [2] lasti
  L2 to L3 -> L10 [4] lasti
  L3 to L4 -> L4 [6] lasti
  L4 to L6 -> L7 [8] lasti
  L6 to L8 -> L10 [4] lasti
  L9 to L10 -> L29 [2] lasti
  L10 to L12 -> L13 [6] lasti
  L12 to L15 -> L29 [2] lasti
  L15 to L16 -> L17 [4] lasti
  L16 to L17 -> L29 [2] lasti
  L17 to L19 -> L20 [6] lasti
  L19 to L22 -> L29 [2] lasti
  L22 to L23 -> L24 [4] lasti
  L23 to L24 -> L29 [2] lasti
  L24 to L26 -> L27 [6] lasti
  L26 to L28 -> L29 [2] lasti
  L29 to L31 -> L32 [4] lasti

```

### tests/test_wal_crash.py

```text
  0           RESUME                   0

  1           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              0 (os)
              STORE_NAME               0 (os)

  2           LOAD_SMALL_INT           0
              LOAD_CONST               2 (('Path',))
              IMPORT_NAME              1 (pathlib)
              IMPORT_FROM              2 (Path)
              STORE_NAME               2 (Path)
              POP_TOP

  3           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              3 (signal)
              STORE_NAME               3 (signal)

  4           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              4 (tempfile)
              STORE_NAME               4 (tempfile)

  5           LOAD_SMALL_INT           0
              LOAD_CONST               1 (None)
              IMPORT_NAME              5 (unittest)
              STORE_NAME               5 (unittest)

  6           LOAD_SMALL_INT           0
              LOAD_CONST               3 (('patch',))
              IMPORT_NAME              6 (unittest.mock)
              IMPORT_FROM              7 (patch)
              STORE_NAME               7 (patch)
              POP_TOP

  8           LOAD_SMALL_INT           0
              LOAD_CONST               4 (('killed_commit', 'run_killed'))
              IMPORT_NAME              8 (bench.wal_faults)
              IMPORT_FROM              9 (killed_commit)
              STORE_NAME               9 (killed_commit)
              IMPORT_FROM             10 (run_killed)
              STORE_NAME              10 (run_killed)
              POP_TOP

  9           LOAD_SMALL_INT           0
              LOAD_CONST               5 (('wal',))
              IMPORT_NAME             11 (pydb_vm.io_layer)
              IMPORT_FROM             12 (wal)
              STORE_NAME              12 (wal)
              POP_TOP

 10           LOAD_SMALL_INT           0
              LOAD_CONST               6 (('empty_page',))
              IMPORT_NAME             13 (pydb_vm.io_layer.page)
              IMPORT_FROM             14 (empty_page)
              STORE_NAME              14 (empty_page)
              POP_TOP

 13           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object WalCrashTests at 0x7db29e04ed30, file "tests/test_wal_crash.py", line 13>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('WalCrashTests')
              LOAD_NAME                5 (unittest)
              LOAD_ATTR               30 (TestCase)
              CALL                     3
              STORE_NAME              16 (WalCrashTests)

 29           LOAD_CONST               9 (<code object killed_checkpoint at 0x4cfcb50, file "tests/test_wal_crash.py", line 29>)
              MAKE_FUNCTION
              STORE_NAME              17 (killed_checkpoint)

 43           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST              10 (<code object CheckpointCrashTests at 0x7db29d7ea230, file "tests/test_wal_crash.py", line 43>)
              MAKE_FUNCTION
              LOAD_CONST              11 ('CheckpointCrashTests')
              LOAD_NAME                5 (unittest)
              LOAD_ATTR               30 (TestCase)
              CALL                     3
              STORE_NAME              18 (CheckpointCrashTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object WalCrashTests at 0x7db29e04ed30, file "tests/test_wal_crash.py", line 13>:
  --           MAKE_CELL                0 (__classdict__)

  13           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('WalCrashTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          13
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  14           LOAD_CONST               1 (<code object test_process_death_during_and_after_commit at 0x4c96010, file "tests/test_wal_crash.py", line 14>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_process_death_during_and_after_commit)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_process_death_during_and_after_commit at 0x4c96010, file "tests/test_wal_crash.py", line 14>:
  14            RESUME                   0

  15            LOAD_CONST               7 (('image', 'commit', 'synced'))
                GET_ITER
        L1:     EXTENDED_ARG             1
                FOR_ITER               458 (to L17)
                STORE_FAST               1 (stage)

  16            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (subTest + NULL|self)
                LOAD_FAST_BORROW         1 (stage)
                LOAD_CONST               2 (('stage',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP
                LOAD_GLOBAL              2 (tempfile)
                LOAD_ATTR                4 (TemporaryDirectory)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               2 (directory)

  17            LOAD_GLOBAL              7 (Path + NULL)
                LOAD_FAST_BORROW         2 (directory)
                LOAD_CONST               3 ('wal')
                CALL                     2
                STORE_FAST               3 (path)

  18            LOAD_GLOBAL              8 (wal)
                LOAD_ATTR               10 (open_wal)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     STORE_FAST               4 (writer)

  19            LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               13 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             15 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               1
                CALL                     1
                POP_TOP

  20            LOAD_SMALL_INT           1
                LOAD_GLOBAL             15 (empty_page + NULL)
                LOAD_SMALL_INT           1
                CALL                     1
                BUILD_TUPLE              2
                LOAD_SMALL_INT           2
                LOAD_GLOBAL             15 (empty_page + NULL)
                LOAD_SMALL_INT           2
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               2
                STORE_FAST               5 (pages)

  21            LOAD_GLOBAL             17 (run_killed + NULL)
                LOAD_GLOBAL             18 (killed_commit)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 69 (writer, pages)
                LOAD_FAST_BORROW         1 (stage)
                CALL                     4
                POP_TOP

  18    L5:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  22    L6:     LOAD_GLOBAL              8 (wal)
                LOAD_ATTR               10 (open_wal)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (path)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     STORE_FAST               4 (writer)
                LOAD_GLOBAL              2 (tempfile)
                LOAD_ATTR               20 (TemporaryFile)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L8:     STORE_FAST               6 (db)

  23            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_GLOBAL              8 (wal)
                LOAD_ATTR               24 (replay)
                PUSH_NULL
                LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               26 (fd)
                LOAD_FAST_BORROW         6 (db)
                LOAD_ATTR               29 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               30 (lsn)
                CALL                     2
                POP_TOP

  24            LOAD_FAST                0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_FAST_BORROW         4 (writer)
                LOAD_ATTR               30 (lsn)
                LOAD_FAST_BORROW         1 (stage)
                LOAD_CONST               1 ('synced')
                COMPARE_OP              88 (bool(==))
                POP_JUMP_IF_FALSE        3 (to L9)
                NOT_TAKEN
                LOAD_SMALL_INT           5
                JUMP_FORWARD             1 (to L10)
        L9:     LOAD_SMALL_INT           2
       L10:     CALL                     2
                POP_TOP

  25            LOAD_FAST                0 (self)
                LOAD_ATTR               23 (assertEqual + NULL|self)
                LOAD_GLOBAL             32 (os)
                LOAD_ATTR               34 (fstat)
                PUSH_NULL
                LOAD_FAST_BORROW         6 (db)
                LOAD_ATTR               29 (fileno + NULL|self)
                CALL                     0
                CALL                     1
                LOAD_ATTR               36 (st_size)

  26            LOAD_FAST_BORROW         1 (stage)
                LOAD_CONST               1 ('synced')
                COMPARE_OP              88 (bool(==))
                POP_JUMP_IF_FALSE        3 (to L11)
                NOT_TAKEN
                LOAD_CONST               5 (12288)
                JUMP_FORWARD             1 (to L12)
       L11:     LOAD_CONST               6 (4096)

  25   L12:     CALL                     2
                POP_TOP

  22   L13:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
       L14:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  16   L15:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
       L16:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          461 (to L1)

  15   L17:     END_FOR
                POP_ITER
                LOAD_CONST               4 (None)
                RETURN_VALUE

  18   L18:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L19)
                NOT_TAKEN
                RERAISE                  2
       L19:     POP_TOP
       L20:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD_NO_INTERRUPT 298 (to L6)

  --   L21:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  22   L22:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L23)
                NOT_TAKEN
                RERAISE                  2
       L23:     POP_TOP
       L24:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 67 (to L14)

  --   L25:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  22   L26:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L27)
                NOT_TAKEN
                RERAISE                  2
       L27:     POP_TOP
       L28:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 78 (to L15)

  --   L29:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  16   L30:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L31)
                NOT_TAKEN
                RERAISE                  2
       L31:     POP_TOP
       L32:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 89 (to L16)

  --   L33:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  16   L34:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L35)
                NOT_TAKEN
                RERAISE                  2
       L35:     POP_TOP
       L36:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             2
                JUMP_BACKWARD          560 (to L1)

  --   L37:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L34 [3] lasti
  L3 to L4 -> L30 [5] lasti
  L4 to L5 -> L18 [7] lasti
  L5 to L7 -> L30 [5] lasti
  L7 to L8 -> L26 [7] lasti
  L8 to L13 -> L22 [9] lasti
  L13 to L14 -> L26 [7] lasti
  L14 to L15 -> L30 [5] lasti
  L15 to L16 -> L34 [3] lasti
  L18 to L20 -> L21 [9] lasti
  L20 to L22 -> L30 [5] lasti
  L22 to L24 -> L25 [11] lasti
  L24 to L26 -> L26 [7] lasti
  L26 to L28 -> L29 [9] lasti
  L28 to L30 -> L30 [5] lasti
  L30 to L32 -> L33 [7] lasti
  L32 to L34 -> L34 [3] lasti
  L34 to L36 -> L37 [5] lasti

Disassembly of <code object killed_checkpoint at 0x4cfcb50, file "tests/test_wal_crash.py", line 29>:
  --            MAKE_CELL                7 (original)

  29            RESUME                   0

  30            LOAD_FAST_BORROW         1 (database)
                LOAD_ATTR                1 (open + NULL|self)
                LOAD_CONST               0 ('r+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L1:     STORE_FAST               3 (db)

  31            LOAD_FAST_BORROW         2 (stage)
                LOAD_CONST               1 ('partial database')
                COMPARE_OP              88 (bool(==))
                POP_JUMP_IF_FALSE        3 (to L2)
                NOT_TAKEN
                LOAD_CONST               2 ('write_page')
                JUMP_FORWARD             1 (to L3)
        L2:     LOAD_CONST               3 ('replace')
        L3:     STORE_FAST               4 (target)

  32            LOAD_FAST_BORROW         4 (target)
                LOAD_CONST               2 ('write_page')
                COMPARE_OP              88 (bool(==))
                POP_JUMP_IF_FALSE        7 (to L4)
                NOT_TAKEN
                LOAD_GLOBAL              2 (wal)
                JUMP_FORWARD             5 (to L5)
        L4:     LOAD_GLOBAL              4 (os)
        L5:     STORE_FAST               5 (module)

  33            LOAD_GLOBAL              7 (getattr + NULL)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (module, target)
                CALL                     2
                STORE_DEREF              7 (original)

  35            LOAD_FAST_BORROW         7 (original)
                BUILD_TUPLE              1
                LOAD_CONST               4 (<code object interrupt at 0x7db29d602130, file "tests/test_wal_crash.py", line 35>)
                MAKE_FUNCTION
                SET_FUNCTION_ATTRIBUTE   8 (closure)
                STORE_FAST               6 (interrupt)

  39            LOAD_GLOBAL              8 (patch)
                LOAD_ATTR               10 (object)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 84 (module, target)
                LOAD_FAST_BORROW         6 (interrupt)
                LOAD_CONST               5 (('side_effect',))
                CALL_KW                  3
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L6:     POP_TOP

  40            LOAD_GLOBAL              2 (wal)
                LOAD_ATTR               12 (checkpoint)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 3 (log, db)
                LOAD_ATTR               15 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                POP_TOP

  39    L7:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP

  30    L8:     LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                LOAD_CONST               6 (None)
                CALL                     3
                POP_TOP
                LOAD_CONST               6 (None)
                RETURN_VALUE

  39    L9:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L10)
                NOT_TAKEN
                RERAISE                  2
       L10:     POP_TOP
       L11:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 26 (to L8)

  --   L12:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  30   L13:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L14)
                NOT_TAKEN
                RERAISE                  2
       L14:     POP_TOP
       L15:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                LOAD_CONST               6 (None)
                RETURN_VALUE

  --   L16:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L1 to L6 -> L13 [2] lasti
  L6 to L7 -> L9 [4] lasti
  L7 to L8 -> L13 [2] lasti
  L9 to L11 -> L12 [6] lasti
  L11 to L13 -> L13 [2] lasti
  L13 to L15 -> L16 [4] lasti

Disassembly of <code object interrupt at 0x7db29d602130, file "tests/test_wal_crash.py", line 35>:
  --           COPY_FREE_VARS           1

  35           RESUME                   0

  36           LOAD_DEREF               1 (original)
               PUSH_NULL
               LOAD_FAST_BORROW         0 (args)
               PUSH_NULL
               CALL_FUNCTION_EX
               POP_TOP

  37           LOAD_GLOBAL              0 (os)
               LOAD_ATTR                2 (kill)
               PUSH_NULL
               LOAD_GLOBAL              0 (os)
               LOAD_ATTR                4 (getpid)
               PUSH_NULL
               CALL                     0
               LOAD_GLOBAL              6 (signal)
               LOAD_ATTR                8 (SIGKILL)
               CALL                     2
               POP_TOP
               LOAD_CONST               0 (None)
               RETURN_VALUE

Disassembly of <code object CheckpointCrashTests at 0x7db29d7ea230, file "tests/test_wal_crash.py", line 43>:
  --           MAKE_CELL                0 (__classdict__)

  43           RESUME                   0
               LOAD_NAME                0 (__name__)
               STORE_NAME               1 (__module__)
               LOAD_CONST               0 ('CheckpointCrashTests')
               STORE_NAME               2 (__qualname__)
               LOAD_SMALL_INT          43
               STORE_NAME               3 (__firstlineno__)
               LOAD_LOCALS
               STORE_DEREF              0 (__classdict__)

  44           LOAD_CONST               1 (<code object test_recovery_after_interrupted_checkpoint at 0x4c4ea70, file "tests/test_wal_crash.py", line 44>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_recovery_after_interrupted_checkpoint)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object test_recovery_after_interrupted_checkpoint at 0x4c4ea70, file "tests/test_wal_crash.py", line 44>:
  44            RESUME                   0

  45            LOAD_CONST               9 (('partial database', 'replaced WAL'))
                GET_ITER
        L1:     EXTENDED_ARG             1
                FOR_ITER               408 (to L13)
                STORE_FAST               1 (stage)

  46            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR                1 (subTest + NULL|self)
                LOAD_FAST_BORROW         1 (stage)
                LOAD_CONST               1 (('stage',))
                CALL_KW                  1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L2:     POP_TOP
                LOAD_GLOBAL              2 (tempfile)
                LOAD_ATTR                4 (TemporaryDirectory)
                PUSH_NULL
                CALL                     0
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L3:     STORE_FAST               2 (directory)

  47            LOAD_GLOBAL              7 (Path + NULL)
                LOAD_FAST_BORROW         2 (directory)
                LOAD_CONST               2 ('wal')
                CALL                     2
                LOAD_GLOBAL              7 (Path + NULL)
                LOAD_FAST_BORROW         2 (directory)
                LOAD_CONST               3 ('db')
                CALL                     2
                STORE_FAST_STORE_FAST   67 (database, log)

  48            LOAD_FAST_BORROW         4 (database)
                LOAD_ATTR                9 (touch + NULL|self)
                CALL                     0
                POP_TOP

  49            LOAD_GLOBAL             10 (wal)
                LOAD_ATTR               12 (open_wal)
                PUSH_NULL
                LOAD_FAST_BORROW         3 (log)
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L4:     STORE_FAST               5 (writer)

  50            LOAD_FAST_BORROW         5 (writer)
                LOAD_ATTR               15 (commit + NULL|self)
                LOAD_SMALL_INT           0
                LOAD_GLOBAL             17 (empty_page + NULL)
                LOAD_SMALL_INT           0
                CALL                     1
                BUILD_TUPLE              2
                LOAD_SMALL_INT           1
                LOAD_GLOBAL             17 (empty_page + NULL)
                LOAD_SMALL_INT           1
                CALL                     1
                BUILD_TUPLE              2
                BUILD_LIST               2
                CALL                     1
                POP_TOP

  49    L5:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  51    L6:     LOAD_GLOBAL             19 (run_killed + NULL)
                LOAD_GLOBAL             20 (killed_checkpoint)
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 52 (log, database)
                LOAD_FAST_BORROW         1 (stage)
                CALL                     4
                POP_TOP

  52            LOAD_FAST_BORROW         4 (database)
                LOAD_ATTR               23 (open + NULL|self)
                LOAD_CONST               5 ('r+b')
                CALL                     1
                COPY                     1
                LOAD_SPECIAL             1 (__exit__)
                SWAP                     2
                SWAP                     3
                LOAD_SPECIAL             0 (__enter__)
                CALL                     0
        L7:     STORE_FAST               6 (db)

  53            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (assertEqual + NULL|self)
                LOAD_GLOBAL             10 (wal)
                LOAD_ATTR               26 (checkpoint)
                PUSH_NULL
                LOAD_FAST_BORROW_LOAD_FAST_BORROW 54 (log, db)
                LOAD_ATTR               29 (fileno + NULL|self)
                CALL                     0
                CALL                     2
                LOAD_SMALL_INT           3
                CALL                     2
                POP_TOP

  54            LOAD_CONST              10 ((0, 1))
                GET_ITER
        L8:     FOR_ITER               103 (to L9)
                STORE_FAST               7 (page_id)

  55            LOAD_GLOBAL             17 (empty_page + NULL)
                LOAD_FAST_BORROW         7 (page_id)
                CALL                     1
                STORE_FAST               8 (expected)

  56            LOAD_FAST_BORROW         7 (page_id)
                LOAD_SMALL_INT           1
                BINARY_OP                0 (+)
                LOAD_ATTR               31 (to_bytes + NULL|self)
                LOAD_SMALL_INT           8
                LOAD_CONST               6 ('little')
                CALL                     2
                LOAD_FAST_BORROW         8 (expected)
                LOAD_CONST               7 (slice(4, 12, None))
                STORE_SUBSCR

  57            LOAD_FAST_BORROW         0 (self)
                LOAD_ATTR               25 (assertEqual + NULL|self)
                LOAD_GLOBAL             32 (os)
                LOAD_ATTR               34 (pread)
                PUSH_NULL
                LOAD_FAST_BORROW         6 (db)
                LOAD_ATTR               29 (fileno + NULL|self)
                CALL                     0
                LOAD_CONST               8 (4096)
                LOAD_FAST_BORROW         7 (page_id)
                LOAD_CONST               8 (4096)
                BINARY_OP                5 (*)
                CALL                     3
                LOAD_FAST_BORROW         8 (expected)
                CALL                     2
                POP_TOP
                JUMP_BACKWARD          105 (to L8)

  54    L9:     END_FOR
                POP_ITER

  52   L10:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP

  46   L11:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
       L12:     LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                LOAD_CONST               4 (None)
                CALL                     3
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          411 (to L1)

  45   L13:     END_FOR
                POP_ITER
                LOAD_CONST               4 (None)
                RETURN_VALUE

  49   L14:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L15)
                NOT_TAKEN
                RERAISE                  2
       L15:     POP_TOP
       L16:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 251 (to L6)

  --   L17:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  52   L18:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L19)
                NOT_TAKEN
                RERAISE                  2
       L19:     POP_TOP
       L20:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 58 (to L11)

  --   L21:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  46   L22:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L23)
                NOT_TAKEN
                RERAISE                  2
       L23:     POP_TOP
       L24:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                JUMP_BACKWARD_NO_INTERRUPT 69 (to L12)

  --   L25:     COPY                     3
                POP_EXCEPT
                RERAISE                  1

  46   L26:     PUSH_EXC_INFO
                WITH_EXCEPT_START
                TO_BOOL
                POP_JUMP_IF_TRUE         2 (to L27)
                NOT_TAKEN
                RERAISE                  2
       L27:     POP_TOP
       L28:     POP_EXCEPT
                POP_TOP
                POP_TOP
                POP_TOP
                EXTENDED_ARG             1
                JUMP_BACKWARD          490 (to L1)

  --   L29:     COPY                     3
                POP_EXCEPT
                RERAISE                  1
ExceptionTable:
  L2 to L3 -> L26 [3] lasti
  L3 to L4 -> L22 [5] lasti
  L4 to L5 -> L14 [7] lasti
  L5 to L7 -> L22 [5] lasti
  L7 to L10 -> L18 [7] lasti
  L10 to L11 -> L22 [5] lasti
  L11 to L12 -> L26 [3] lasti
  L14 to L16 -> L17 [9] lasti
  L16 to L18 -> L22 [5] lasti
  L18 to L20 -> L21 [9] lasti
  L20 to L22 -> L22 [5] lasti
  L22 to L24 -> L25 [7] lasti
  L24 to L26 -> L26 [3] lasti
  L26 to L28 -> L29 [5] lasti

```

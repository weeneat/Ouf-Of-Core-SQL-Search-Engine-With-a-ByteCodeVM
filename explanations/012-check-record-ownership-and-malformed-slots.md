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
              LOAD_CONST               6 (<code object PageHeader at 0x76a3ce582830, file "pydb_vm/io_layer/page.py", line 14>)
              MAKE_FUNCTION
              LOAD_CONST               7 ('PageHeader')
              LOAD_NAME                4 (NamedTuple)
              CALL                     3
              STORE_NAME              10 (PageHeader)

 21           LOAD_CONST               8 (<code object __annotate__ at 0x76a3ce582730, file "pydb_vm/io_layer/page.py", line 21>)
              MAKE_FUNCTION
              LOAD_CONST               9 (<code object empty_page at 0x76a3ce503840, file "pydb_vm/io_layer/page.py", line 21>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              11 (empty_page)

 30           LOAD_CONST              10 (<code object __annotate__ at 0x76a3ce4f5fb0, file "pydb_vm/io_layer/page.py", line 30>)
              MAKE_FUNCTION
              LOAD_CONST              11 (<code object read_page_header at 0x5c86790, file "pydb_vm/io_layer/page.py", line 30>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              12 (read_page_header)

 44           LOAD_CONST              12 (<code object __annotate__ at 0x76a3ce50c470, file "pydb_vm/io_layer/page.py", line 44>)
              MAKE_FUNCTION
              LOAD_CONST              13 (<code object insert_record at 0x5cb6440, file "pydb_vm/io_layer/page.py", line 44>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              13 (insert_record)

 65           LOAD_CONST              14 (<code object __annotate__ at 0x76a3ce466890, file "pydb_vm/io_layer/page.py", line 65>)
              MAKE_FUNCTION
              LOAD_CONST              15 (<code object read_record at 0x5ccda60, file "pydb_vm/io_layer/page.py", line 65>)
              MAKE_FUNCTION
              SET_FUNCTION_ATTRIBUTE  16 (annotate)
              STORE_NAME              14 (read_record)
              LOAD_CONST              16 (None)
              RETURN_VALUE

Disassembly of <code object PageHeader at 0x76a3ce582830, file "pydb_vm/io_layer/page.py", line 14>:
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
               LOAD_CONST               1 (<code object __annotate__ at 0x76a3ce4f60d0, file "pydb_vm/io_layer/page.py", line 14>)
               MAKE_FUNCTION
               SET_FUNCTION_ATTRIBUTE   8 (closure)
               STORE_NAME               4 (__annotate_func__)
               LOAD_CONST               2 (())
               STORE_NAME               5 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               6 (__classdictcell__)
               LOAD_CONST               3 (None)
               RETURN_VALUE

Disassembly of <code object __annotate__ at 0x76a3ce4f60d0, file "pydb_vm/io_layer/page.py", line 14>:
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

Disassembly of <code object __annotate__ at 0x76a3ce582730, file "pydb_vm/io_layer/page.py", line 21>:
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

Disassembly of <code object empty_page at 0x76a3ce503840, file "pydb_vm/io_layer/page.py", line 21>:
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

Disassembly of <code object __annotate__ at 0x76a3ce4f5fb0, file "pydb_vm/io_layer/page.py", line 30>:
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

Disassembly of <code object read_page_header at 0x5c86790, file "pydb_vm/io_layer/page.py", line 30>:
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

Disassembly of <code object __annotate__ at 0x76a3ce50c470, file "pydb_vm/io_layer/page.py", line 44>:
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

Disassembly of <code object insert_record at 0x5cb6440, file "pydb_vm/io_layer/page.py", line 44>:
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

Disassembly of <code object __annotate__ at 0x76a3ce466890, file "pydb_vm/io_layer/page.py", line 65>:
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

Disassembly of <code object read_record at 0x5ccda60, file "pydb_vm/io_layer/page.py", line 65>:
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
              LOAD_CONST               3 (<code object EmptyPageTests at 0x7f7fcd982830, file "tests/test_page.py", line 6>)
              MAKE_FUNCTION
              LOAD_CONST               4 ('EmptyPageTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               7 (EmptyPageTests)

 19           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               5 (<code object ReadPageHeaderTests at 0x7f7fcd90c470, file "tests/test_page.py", line 19>)
              MAKE_FUNCTION
              LOAD_CONST               6 ('ReadPageHeaderTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               8 (ReadPageHeaderTests)

 54           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               7 (<code object InsertRecordTests at 0x7f7fcd90c360, file "tests/test_page.py", line 54>)
              MAKE_FUNCTION
              LOAD_CONST               8 ('InsertRecordTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME               9 (InsertRecordTests)

 99           LOAD_BUILD_CLASS
              PUSH_NULL
              LOAD_CONST               9 (<code object ReadRecordTests at 0x7f7fcd982730, file "tests/test_page.py", line 99>)
              MAKE_FUNCTION
              LOAD_CONST              10 ('ReadRecordTests')
              LOAD_NAME                0 (unittest)
              LOAD_ATTR               12 (TestCase)
              CALL                     3
              STORE_NAME              10 (ReadRecordTests)
              LOAD_CONST               1 (None)
              RETURN_VALUE

Disassembly of <code object EmptyPageTests at 0x7f7fcd982830, file "tests/test_page.py", line 6>:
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

   7           LOAD_CONST               1 (<code object test_binary_layout at 0x7f7fcd8b4b30, file "tests/test_page.py", line 7>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_binary_layout)

  11           LOAD_CONST               2 (<code object test_page_id_bounds at 0x7f7fcd9c6ad0, file "tests/test_page.py", line 11>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_page_id_bounds)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_binary_layout at 0x7f7fcd8b4b30, file "tests/test_page.py", line 7>:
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

Disassembly of <code object test_page_id_bounds at 0x7f7fcd9c6ad0, file "tests/test_page.py", line 11>:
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

Disassembly of <code object ReadPageHeaderTests at 0x7f7fcd90c470, file "tests/test_page.py", line 19>:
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

  20           LOAD_CONST               1 (<code object test_reads_new_page at 0x7f7fcd8394d0, file "tests/test_page.py", line 20>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_reads_new_page)

  27           LOAD_CONST               2 (<code object test_reads_full_page_with_one_record at 0x7f7fcdae0cb0, file "tests/test_page.py", line 27>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_reads_full_page_with_one_record)

  34           LOAD_CONST               3 (<code object test_requires_exactly_one_page at 0x7f7fcd9c6cc0, file "tests/test_page.py", line 34>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_requires_exactly_one_page)

  39           LOAD_CONST               4 (<code object test_rejects_impossible_region_boundaries at 0x2c729ab0, file "tests/test_page.py", line 39>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_rejects_impossible_region_boundaries)
               LOAD_CONST               5 (())
               STORE_NAME               8 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               9 (__classdictcell__)
               LOAD_CONST               6 (None)
               RETURN_VALUE

Disassembly of <code object test_reads_new_page at 0x7f7fcd8394d0, file "tests/test_page.py", line 20>:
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

Disassembly of <code object test_reads_full_page_with_one_record at 0x7f7fcdae0cb0, file "tests/test_page.py", line 27>:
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

Disassembly of <code object test_requires_exactly_one_page at 0x7f7fcd9c6cc0, file "tests/test_page.py", line 34>:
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

Disassembly of <code object test_rejects_impossible_region_boundaries at 0x2c729ab0, file "tests/test_page.py", line 39>:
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

Disassembly of <code object InsertRecordTests at 0x7f7fcd90c360, file "tests/test_page.py", line 54>:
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

  55           LOAD_CONST               1 (<code object test_two_inserts_preserve_records_and_page_identity at 0x2c7b9a30, file "tests/test_page.py", line 55>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_two_inserts_preserve_records_and_page_identity)

  67           LOAD_CONST               2 (<code object test_record_and_slot_exactly_fill_page at 0x7f7fcd9c6eb0, file "tests/test_page.py", line 67>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_record_and_slot_exactly_fill_page)

  75           LOAD_CONST               3 (<code object test_empty_record_still_occupies_a_slot at 0x7f7fcd9ccab0, file "tests/test_page.py", line 75>)
               MAKE_FUNCTION
               STORE_NAME               6 (test_empty_record_still_occupies_a_slot)

  81           LOAD_CONST               4 (<code object test_one_byte_short_preserves_every_byte at 0x7f7fcdb1fdd0, file "tests/test_page.py", line 81>)
               MAKE_FUNCTION
               STORE_NAME               7 (test_one_byte_short_preserves_every_byte)

  90           LOAD_CONST               5 (<code object test_invalid_header_preserves_every_byte at 0x7f7fcd8396b0, file "tests/test_page.py", line 90>)
               MAKE_FUNCTION
               STORE_NAME               8 (test_invalid_header_preserves_every_byte)
               LOAD_CONST               6 (())
               STORE_NAME               9 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME              10 (__classdictcell__)
               LOAD_CONST               7 (None)
               RETURN_VALUE

Disassembly of <code object test_two_inserts_preserve_records_and_page_identity at 0x2c7b9a30, file "tests/test_page.py", line 55>:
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

Disassembly of <code object test_record_and_slot_exactly_fill_page at 0x7f7fcd9c6eb0, file "tests/test_page.py", line 67>:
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

Disassembly of <code object test_empty_record_still_occupies_a_slot at 0x7f7fcd9ccab0, file "tests/test_page.py", line 75>:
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

Disassembly of <code object test_one_byte_short_preserves_every_byte at 0x7f7fcdb1fdd0, file "tests/test_page.py", line 81>:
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

Disassembly of <code object test_invalid_header_preserves_every_byte at 0x7f7fcd8396b0, file "tests/test_page.py", line 90>:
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

Disassembly of <code object ReadRecordTests at 0x7f7fcd982730, file "tests/test_page.py", line 99>:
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

 100           LOAD_CONST               1 (<code object test_returns_an_immutable_copy_for_each_slot at 0x2c6ea660, file "tests/test_page.py", line 100>)
               MAKE_FUNCTION
               STORE_NAME               4 (test_returns_an_immutable_copy_for_each_slot)

 111           LOAD_CONST               2 (<code object test_rejects_absent_slots_and_corrupt_bounds at 0x2c7dd860, file "tests/test_page.py", line 111>)
               MAKE_FUNCTION
               STORE_NAME               5 (test_rejects_absent_slots_and_corrupt_bounds)
               LOAD_CONST               3 (())
               STORE_NAME               6 (__static_attributes__)
               LOAD_FAST_BORROW         0 (__classdict__)
               STORE_NAME               7 (__classdictcell__)
               LOAD_CONST               4 (None)
               RETURN_VALUE

Disassembly of <code object test_returns_an_immutable_copy_for_each_slot at 0x2c6ea660, file "tests/test_page.py", line 100>:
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

Disassembly of <code object test_rejects_absent_slots_and_corrupt_bounds at 0x2c7dd860, file "tests/test_page.py", line 111>:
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
# 012 · Check record ownership and malformed slots

Exercise empty records, immutable copies, invalid slot numbers, truncated input and out-of-range payloads. 13 tests passed.

The warm, 64-byte read copies slot zero from a single immutable page. The proxy slices at a known offset and skips decoding and validation. Lookup is constant in the number of slots, with time and result storage proportional to the payload length.

```sh
python3 -m bench.measure 'Check record ownership and malformed slots' 'from pydb_vm.io_layer.page import empty_page,insert_record,read_record; buf=empty_page(0); insert_record(buf,bytes(64)); data=bytes(buf)' 'read_record(data,0)' 'data[-64:]' -n 10000 -g 1
```

```text
Check record ownership and malformed slots
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 10000 × 1 ops per trial
current: 1567.17 ns/op (range 1509.59–1600.55)
ideal: 68.26 ns/op (range 64.73–72.99)
practical estimate (observed Q1): 1557.94 ns/op
Practical / ideal throughput: 4.4%
Current / practical throughput: 99.4%
```

## Interpreter bytecode for the engine and tests

### pydb_vm/io_layer/page.py

```text

```

### tests/test_page.py

```text

```

# 002 · What makes 4,096 bytes an empty database page?

At commit `6e25b22`, the engine can construct one kind of object in memory. Give `empty_page` an integer page ID and it returns a fresh 4,096-byte buffer containing the header of an empty data page. Consider page 258. If you hand its bytes to another programmer, how can they recover the ID and tell that it contains zero rows?

## Read page.py in execution order

The opening quoted string is the module docstring. Importing the module makes its description available as `__doc__`. The import brings in `Struct`, Python's standard-library tool for describing how numbers occupy bytes. The two module constants are created at import time and reused across calls.

`PAGE_SIZE = 4096` chooses a fixed unit of storage. With fixed-size pages, a future pager can locate physical page number n at byte offset n × 4096 under zero-based numbering. The comment above `PAGE_HEADER` gives human names to the fields. Their order matters because the bytes themselves contain no field names.

`PAGE_HEADER = Struct("<IQHH")` establishes the agreement between writer and reader. The leading `<` sets little-endian byte order, standard field widths and zero alignment padding. Each letter describes one unsigned integer. Reading left to right gives this layout for page 258.

| Page offsets | Format | Actual bytes in hex | Decoded meaning |
| --- | --- | --- | --- |
| 0–3 | I, 4 bytes | 02 01 00 00 | Page ID 258, equal to 2 + 1 × 256 |
| 4–11 | Q, 8 bytes | 00 00 00 00 00 00 00 00 | Initial log sequence number 0, reserved for recovery |
| 12–13 | H, 2 bytes | 00 10 | Start of record data at 4096, equal to 0 + 16 × 256 |
| 14–15 | H, 2 bytes | 00 00 | Slot count 0 |

The function definition names its argument `page_id`. The annotations say callers should pass an integer and can expect a mutable byte array. Python uses the function's indented docstring for help text. Execution of the body starts when a caller invokes the function.

1. `if not 0 <= page_id < 2**32` checks the representable range. Four bytes give 32 bits, hence 2³² distinct patterns. Starting at zero makes 2³² − 1 the largest unsigned ID. The value 258 passes. An ID of −1 reaches `raise ValueError(...)` and exits before allocation.
2. `page = bytearray(PAGE_SIZE)` allocates 4,096 zero bytes. Its mutability lets us initialize the header in place and lets a future insertion routine edit the same page.
3. In `PAGE_HEADER.pack_into(page, 0, page_id, 0, PAGE_SIZE, 0)`, the first two arguments specify the destination buffer and the byte offset where writing begins. Only the remaining four arguments become field values. The call writes the 16 header bytes shown above. With `pack` we would get a separate header object and need to copy it into the page.
4. `return page` hands that buffer to the caller. A second call allocates a separate buffer. Both calls operate entirely in memory.

## Why the start of record data is 4096

Draw a line immediately after byte 4095. Its position is 4096. A record covering the last 20 bytes would occupy the half-open interval [4076, 4096), which includes 4076 and excludes 4096. An empty record region occupies [4096, 4096), whose length is zero. In both cases subtracting the start from the end gives the length.

This resolves the preceding walkthrough's exercise. Under its assumed four-byte slot size, the first slot would occupy [16, 20) and the record would occupy [4076, 4096). That leaves [20, 4076), or 4,056 free bytes. The current constructor produces the state before that hypothetical insertion.

## Read test_page.py as an independent reader

`import unittest` brings in the test framework. The second import loads the constructor through its project module path. `EmptyPageTests(unittest.TestCase)` inherits assertion methods, and discovery finds the two methods beginning with `test_`. Inside each method, `self` refers to the test instance.

In `test_binary_layout`, `bytes.fromhex(...)` turns each written pair of hex digits into one byte and ignores the separating spaces. The test uses ID `0x12345678`, whose four different bytes make their order visible. `header + bytes(4080)` appends the expected zero-filled space. `self.assertEqual` compares that full 4,096-byte expectation with the constructor's output. If both the constructor and the test used the same mistaken packing format, they could agree on the wrong layout. The literal bytes give an independent check.

In `test_page_id_bounds`, the first loop calls the constructor with each legal endpoint. `[:4]` selects offsets 0 through 3. `int.from_bytes(..., "little")` decodes them, and the assertion checks that this recovers the supplied ID. The second loop tries the adjacent illegal values, −1 and 2³². Each `with self.assertRaises(ValueError)` checks that the indented call raises the specified exception. Both tests passed with `python3 -m unittest discover -s tests -v`.

**Try reading the bytes yourself.** For page ID 513, what four bytes should appear at offsets 0–3? Which header bytes would you inspect to decide whether the page has any slots?

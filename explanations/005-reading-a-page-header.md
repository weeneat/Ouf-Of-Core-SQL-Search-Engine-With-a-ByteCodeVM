# 005 · How does the reader know whether the header makes sense?

At commit `22a41dd` we can follow page 513 in both directions. The writer takes a number and produces a page of bytes. The reader takes an entire page and returns four numbers after checking that the regions described by its header can fit.

## From 513 to bytes and back

The module docstring describes the file. The two imports supply `Struct` for the binary layout and `NamedTuple` for giving the decoded fields names. The writer and reader share these definitions.

- `PAGE_SIZE = 4096` gives the total byte count. Valid byte positions run from 0 through 4095.
- `PAGE_HEADER = Struct("<IQHH")` describes four unsigned integers of widths 4, 8, 2 and 2 bytes, with little-endian ordering and no padding. Its `.size` is 16.
- `SLOT_SIZE = 4` reserves two bytes for a record's starting offset and two for its length in each slot. A slot tells a reader where to find one record. The directory is the sequence of these slots immediately after the header.
- `class PageHeader(NamedTuple)` defines an immutable tuple with fields named `page_id`, `lsn`, `record_start` and `slot_count`, in that order. The four `int` annotations describe the Python values. The Struct supplies their widths in the page. Using names lets the check say `header.record_start` where a plain tuple would require remembering what `header[2]` means.

`empty_page(513)` first checks that 513 fits the unsigned four-byte ID field. An out-of-range ID raises `ValueError`. For 513, `bytearray(PAGE_SIZE)` allocates 4096 zero bytes. `pack_into(page, 0, page_id, 0, PAGE_SIZE, 0)` starts at offset 0 of that array and writes the ID, initial log sequence number, record boundary and slot count. The function returns the same array. Its first 16 bytes are:

```text
01 02 00 00 | 00 00 00 00 00 00 00 00 | 00 10        | 00 00
ID 513      | log sequence number 0    | boundary 4096 | slots 0
```

## Follow read_page_header one line at a time

1. `def read_page_header(page: bytes | bytearray) -> PageHeader` describes a reader for either immutable bytes or a mutable byte array. It reads either input in place.
2. `if len(page) != PAGE_SIZE` checks the entire buffer length. A 16-byte buffer could contain a perfectly decodable header claiming that records start at 4096. Requiring the whole page catches the missing 4080 bytes. The error's f-string includes both the expected and actual lengths.
3. `PAGE_HEADER.unpack_from(page)` starts at offset 0 by default, reads exactly the first 16 bytes and returns `(513, 0, 4096, 0)`. The star in `PageHeader(*...)` passes those numbers as four positional arguments. For this page it means `PageHeader(513, 0, 4096, 0)`. These are decoded values. Later edits to the byte array do not update this tuple.
4. `slots_end = PAGE_HEADER.size + header.slot_count * SLOT_SIZE` computes the first offset after the directory. With zero slots it is 16. With one slot, bytes 16–19 belong to that slot and the end is 20.
5. `if header.record_start > PAGE_SIZE` rejects a record boundary beyond the page. The boundary may equal 4096 because a boundary can sit just after the last byte.
6. `if slots_end > header.record_start` rejects overlap. With one slot, 19 would place the first record byte inside the slot. At 20 the two regions meet exactly. This is why the check uses strict greater-than.
7. `return header` returns the four named fields. This operation checks page length and header geometry. Checking the offset and length inside each slot would require reading the slot itself.

## Where the tests get their evidence

`import unittest` provides discovery and assertions. The tests import both project functions. Both test classes inherit `unittest.TestCase`, so their `test_` methods run and can use assertions through `self`.

1. **Writer layout.** `bytes.fromhex` builds a literal expected header. The ID 0x12345678 has four distinct bytes, making their order visible. The test appends 4080 zero bytes and compares the entire result with `empty_page` output.
2. **Writer ID bounds.** The first loop decodes the first four bytes for the smallest and largest legal IDs. The second tries the two adjacent illegal values. `assertRaises(ValueError)` succeeds when the constructor rejects each one.
3. **Read a new page.** `read_page_header(empty_page(513))` connects the writer to the reader. Four named assertions verify 513, 0, 4096 and 0. This exercises a mutable input.
4. **Read an exact fit.** This test constructs immutable bytes by hand, independently of the writer. In the eight-byte LSN, the first and fifth bytes each contain 1, giving 1 + 2³². The header's final fields say that records start at 20 and one slot exists. The slot fixture encodes offset 20 (`14 00`) and length 4076 (`ec 0f`). Appending 4076 zero bytes gives 16 + 4 + 4076 = 4096 bytes. The assertion compares the returned named tuple to the expected four values. The independently built page also checks that a reader accepts a nonzero LSN wider than 32 bits.
5. **Require one whole page.** The test calls the reader with lengths 0, 16, 4095 and 4097. Each `subTest(length=length)` labels the case so a failure identifies the length. The accompanying `assertRaises` expects a rejection for each call.
6. **Reject impossible boundaries.** The loop unpacks each pair into `start, count`. It creates a fresh valid page per case. `start.to_bytes(2, "little")` encodes the new value into bytes 12–13 via slice `[12:14]`. The analogous assignment to `[14:16]` sets the count. Editing just those bytes preserves the page length, forcing the reader to consider the geometry. A start of 4097 exceeds the page. A start of 15 overlaps the header. A start of 19 overlaps a single slot. A count of 1021 would put the directory end at 16 + 4084 = 4100, beyond the page even with record_start set to 4096.

All six tests passed with `python3 -m unittest discover -s tests -v`.

**Your turn.** A page claims two slots and a record start of 24. Which byte is the last byte of the second slot? Would changing the record start to 23 pass the reader's checks?

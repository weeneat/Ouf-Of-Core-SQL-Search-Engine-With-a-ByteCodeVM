# 001 · What bytes represent a page with no rows?

Suppose the database needs page number `0x12345678`. This call constructs its bytes in memory. Writing those bytes to a file comes in a later milestone.

## Follow the function in source order

1. The module docstring describes the file's purpose. `from struct import Struct` imports the standard-library tool that writes Python integers into fixed-width binary fields.
2. `PAGE_SIZE = 4096` gives every data page the same length. Later a pager can multiply a physical page number by this length to find its file offset.
3. The comment names the four fields in storage order. `Struct("<IQHH")` defines the layout once. The less-than sign selects little-endian byte order, standard sizes and no alignment padding. The letters reserve 4, 8, 2 and 2 bytes for unsigned integers. An explicit format keeps files portable across machines with different native layouts.
4. `def empty_page(page_id: int) -> bytearray` names the input and return types. The annotations help readers and type checkers. The function docstring specifies what callers receive.
5. The range check accepts integer IDs from zero through 4,294,967,295. Outside that range the function raises a descriptive error before allocating a page.
6. `bytearray(PAGE_SIZE)` creates 4,096 zero bytes. The array is mutable because later operations will write slot entries and records into it.
7. `pack_into(page, 0, page_id, 0, PAGE_SIZE, 0)` starts writing at offset zero of the existing array. The four field values mean this page ID, no logged change yet, an empty record region beginning at the end of the page, and zero slots.
8. `return page` hands that same array to the caller.

| Byte offsets | Bytes for this call | Meaning |
| --- | --- | --- |
| 0–3 | 78 56 34 12 | The least significant byte of the page ID comes first. |
| 4–11 | 00 00 00 00 00 00 00 00 | The initial log sequence number is zero. |
| 12–13 | 00 10 | 0x1000 equals 4096. The range [4096, 4096) contains no record bytes. |
| 14–15 | 00 00 | No slots exist. |
| 16–4095 | All zeros | The page has 4,080 bytes available for slots and records together. |

## How the tests could catch a real mistake

The first import supplies Python's test runner and assertions. The second imports the same function a future pager will call. The class inherits from `unittest.TestCase`, so discovery runs its two `test_` methods. Each method receives the test instance as `self`.

The first method spells out the expected header in hex. `bytes.fromhex` converts those pairs into bytes and ignores the spaces. Appending `bytes(4080)` gives an independently specified full page. The equality assertion catches reversed byte order, a misplaced field, and an incorrect total size.

The second method loops over the smallest and largest legal IDs. The slice `[:4]` takes the first four bytes, and `int.from_bytes` decodes them for comparison with the input. The next loop tries one integer just outside each boundary. Each `with self.assertRaises(ValueError)` block fails unless the call raises the expected error.

**Reason it through.** If the first record occupies the last 20 bytes, what offset should replace 4096 in the header? If its slot entry takes four bytes at the front, how many free bytes remain between that slot and the record?

# Project evidence

| Milestone | Implemented and verified | Reproduce |
| --- | --- | --- |
| 001 · Empty data page | Encode a 4,096-byte page with a 16-byte little-endian header. Check its complete byte representation and the boundaries of its 32-bit ID. | `python3 -m unittest discover -s tests -v` |
| 002 · Read page headers | Decode all four fields from a full page, accept an exact fit and reject invalid page lengths and overlapping regions. Six unit tests pass across both milestones. | `python3 -m unittest discover -s tests -v` |

## Current résumé bullets

- Implemented binary header encoding and decoding for 4 KiB slotted database pages in Python, with six unit tests covering byte layout, page ID bounds, exact fits, and malformed page headers or lengths.
- Benchmarked 4 KiB pages in memory on CPython 3.14.4, measuring median header reads with boundary validation of 417 ns on empty pages and 432 ns on pages filled with 816 one-byte records.

**Performance evidence.** At commit `22a41dd`, the median of nine trial averages (100,000 calls each) was 300 ns for creation and 419 ns for header reads on an Intel Core i7-10750H. Respective trial ranges were 297–309 ns and 415–426 ns. The local report at `explanations/006-page-performance.md` contains the benchmark script and disassembly.

At `887e38c`, the same benchmark measured 306.8 ns for creation and 420.5 ns for empty-page header reads. A separate occupancy experiment on the same machine timed only header reads on prebuilt pages. With 10,000 warm-up calls per case and nine trials of 100,000 calls, the empty-page median was 416.8 ns (411.7–475.9) and the full-page median was 432.4 ns (428.5–436.6). The full page held 816 four-byte slots and 816 one-byte records. Both reproduction scripts and the engine and test bytecode are in `explanations/007-page-header-occupancy.md`.

**Next commit.** Insert one variable-length record into a page. Check the payload and slot both fit before mutating the page, and verify that a failed insertion preserves its original bytes.

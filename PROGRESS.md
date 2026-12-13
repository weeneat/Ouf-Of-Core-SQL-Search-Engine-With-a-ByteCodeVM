# Project evidence

| Milestone | Implemented and verified | Reproduce |
| --- | --- | --- |
| 001 · Empty data page | Encode a 4,096-byte page with a 16-byte little-endian header. Check its complete byte representation and the boundaries of its 32-bit ID. | `python3 -m unittest discover -s tests -v` |
| 002 · Read page headers | Decode all four fields from a full page, accept an exact fit and reject invalid page lengths and overlapping regions. Six unit tests pass across both milestones. | `python3 -m unittest discover -s tests -v` |
| 003 · Insert a record | Append a slot and copy a variable-length payload into a 4 KiB page. Five insertion tests cover successive inserts, empty and exact-fit payloads, and whole-page preservation on invalid headers or insufficient space. All 11 tests pass. | `python3 -m unittest discover -s tests -v` |
| 011 · Read a record by slot | Read slot zero from warm immutable 4 KiB pages and return an owned bytes value. The round-trip test recovers the bytes inserted at the returned slot. 12 tests pass. | `PYTHONPATH=. python3 bench/read_record_perf.py` |
| 012 · Check record ownership and malformed slots | Exercise empty records, immutable copies, invalid slot numbers, truncated input and out-of-range payloads. 13 tests passed. | [Run 012](BENCHMARKS.md#012--check-record-ownership-and-malformed-slots) |
| 013 · Read complete pages at fixed offsets | Handle interrupted reads, short transfers and truncated pages while preserving the file cursor. 15 tests passed. | [Run 013](BENCHMARKS.md#013--read-complete-pages-at-fixed-offsets) |
| 014 · Write complete pages at fixed offsets | Retry short and interrupted writes and reject a stalled write. Tests check adjacent pages and the file cursor. 18 tests passed. | [Run 014](BENCHMARKS.md#014--write-complete-pages-at-fixed-offsets) |
| 015 · Serialize file writers with flock | Hold an exclusive advisory lock across a writer context and release the descriptor on exit. Verify a concurrent reader and a blocked second writer. 19 tests passed. | [Run 015](BENCHMARKS.md#015--serialize-file-writers-with-flock) |
| 016 · Allocate aligned pages across reopen | Assign page IDs from the aligned file length. Reject a partial trailing frame and truncate an incomplete append after a write error. 21 tests passed. | [Run 016](BENCHMARKS.md#016--allocate-aligned-pages-across-reopen) |
| 017 · Append records to a heap file | Reuse free space on the last page or allocate another page. Recover a stored record after reopening the file. 22 tests passed. | [Run 017](BENCHMARKS.md#017--append-records-to-a-heap-file) |
| 018 · Scan heap records in physical order | Read one page at a time. Compare the entire reopened scan with the input and reject a mismatched page ID when the scan reaches it. 23 tests passed. | [Run 018](BENCHMARKS.md#018--scan-heap-records-in-physical-order) |
| 019 · Insert and scan binary records from the CLI | Round-trip binary, empty and exact-fit records through separate CLI processes and report malformed input with its line number. 24 tests passed. | [Run 019](BENCHMARKS.md#019--insert-and-scan-binary-records-from-the-cli) |
| 020 · Pin pages in a bounded buffer pool | Share a resident frame across nested readers and release pins on exceptions. 25 tests passed. | [Run 020](BENCHMARKS.md#020--pin-pages-in-a-bounded-buffer-pool) |
| 021 · Choose unpinned LRU-2 victims | Prefer one-touch pages, then the oldest second-to-last access. Preserve residents if an incoming read fails. 26 tests passed. | [Run 021](BENCHMARKS.md#021--choose-unpinned-lru-2-victims) |
| 022 · Flush dirty frames before eviction | Flush one modified page and refuse to write pinned dirty data. 27 tests passed. | [Run 022](BENCHMARKS.md#022--flush-dirty-frames-before-eviction) |
| 023 · Check log coverage before dirty writes | Inject log and page write failures and verify that retry preserves the dirty victim. 28 tests passed. | [Run 023](BENCHMARKS.md#023--check-log-coverage-before-dirty-writes) |
| 024 · Track cold pages in access order | Keep one-touch frames in arrival order and skip pinned entries during eviction. 29 tests passed. | [Run 024](BENCHMARKS.md#024--track-cold-pages-in-access-order) |
| 025 · Count cache hits and peak occupancy | Check the hit, miss, eviction and resident-frame counts with a small pool. 30 tests passed. | [Run 025](BENCHMARKS.md#025--count-cache-hits-and-peak-occupancy) |
| 026 · Encode and verify CRC32 log frames | Round-trip a page and commit marker. Reject bad tags, lengths and bit flips. 31 tests passed. | [Run 026](BENCHMARKS.md#026--encode-and-verify-crc32-log-frames) |
| 027 · Read complete log frames by offset | Retry short positional reads and recognize an incomplete final frame. 32 tests passed. | [Run 027](BENCHMARKS.md#027--read-complete-log-frames-by-offset) |
| 028 · Identify committed WAL boundaries | Verify increasing LSNs and page counts. Hide the final incomplete group. 33 tests passed. | [Run 028](BENCHMARKS.md#028--identify-committed-wal-boundaries) |
| 029 · Reopen writers at the last commit | Discard an incomplete tail before reuse. Retain the last complete commit LSN. 35 tests passed. | [Run 029](BENCHMARKS.md#029--reopen-writers-at-the-last-commit) |
| 030 · Sync page images before acknowledging commit | Stamp each page with its LSN and require a successful WAL fsync. Simulate short writes and failed sync. 36 tests passed. | [Run 030](BENCHMARKS.md#030--sync-page-images-before-acknowledging-commit) |
| 031 · Replay verified page images | Reject mismatched IDs or LSNs and replay only fully validated groups. Repeating replay leaves the same data. 37 tests passed. | [Run 031](BENCHMARKS.md#031--replay-verified-page-images) |
| 032 · Checkpoint durable pages before WAL replacement | Sync the database, atomically install the synced LSN anchor and sync its directory. 38 tests passed. | [Run 032](BENCHMARKS.md#032--checkpoint-durable-pages-before-wal-replacement) |
| 033 · Persist the WAL name when opening a writer | Open the log and sync its directory before yielding the writer. 39 tests passed. | [Run 033](BENCHMARKS.md#033--persist-the-wal-name-when-opening-a-writer) |
| 034 · Kill writers at three commit boundaries | Kill a writer after one image, inside a commit marker and after sync. Verify the recovered outcomes separately from the commit timing. 40 tests passed. | [Run 034](BENCHMARKS.md#034--kill-writers-at-three-commit-boundaries) |

## Current résumé bullets

- Implemented a CRC32 write-ahead log with monotonic page LSNs, torn-tail recovery and fsync before commit acknowledgment.
- Implemented a 32 MiB LRU-2 buffer pool with scoped pins, dirty-page eviction, a pre-write log barrier and cache counters. Tested pinned-victim exclusion and retries after injected log and page-write failures.
- Built a Linux CLI for inserting and streaming binary records from a paged heap file. Verified cross-process round trips including empty and 4,076-byte records.
- Implemented exact 4 KiB positional I/O with pread and pwrite, including retries for interrupted and partial transfers. Verified cursor isolation, adjacent-page preservation and truncation detection.
- Built 4 KiB slotted pages with variable-length binary records, constant-time slot lookup and checked payload copies. Thirteen tests cover layout, malformed inputs, immutable reads and rejected writes.
- Benchmarked 4 KiB pages in memory on CPython 3.14.4. Median header reads took 417 ns on a reused empty page and 432 ns on a reused full page. Median inserts into preallocated empty pages took 1.21 µs for 64 bytes and 1.43 µs for an exact-fit 4,076-byte record.
- Compared the current inserter with a validated Python prototype and a batched native write reference. For 4,076-byte records, the prototype used 39–43% less time per insert than the current code in two matched in-memory runs.

**Performance evidence.** At commit `8b6ab415e` (recorded as `22a41dd` in the original report), the median of nine trial averages (100,000 calls each) was 300 ns for creation and 419 ns for header reads on an Intel Core i7-10750H. Respective trial ranges were 297–309 ns and 415–426 ns. The local report at `explanations/006-page-performance.md` contains the benchmark script and disassembly.

At `8bb43e1eb` (recorded as `887e38c` in the original report), the same benchmark measured 306.8 ns for creation and 420.5 ns for empty-page header reads. A separate occupancy experiment on the same machine timed only header reads on prebuilt pages. With 10,000 warm-up calls per case and nine trials of 100,000 calls, the empty-page median was 416.8 ns (411.7–475.9) and the full-page median was 432.4 ns (428.5–436.6). The full page held 816 four-byte slots and 816 one-byte records. Both reproduction scripts and the engine and test bytecode are in `explanations/007-page-header-occupancy.md`.

At `79ab5a269` (recorded as `751f829` in the original report), nine warm trials of 16,384 inserts per case on the same CPU and interpreter timed one insert per prebuilt page. The 64-byte median was 1,214.6 ns (trial averages 1,181.9–1,594.6 ns), and the 4,076-byte median was 1,425.4 ns (1,373.5–1,463.3 ns). A separate `tracemalloc` run measured 4,221 peak traced bytes during the exact-fit insert, excluding the existing page and payload. The benchmark script and full disassembly are in `explanations/008-record-insertion-performance.md`.

At `3ef25f6`, two sessions pinned to logical CPU 0 compared exact-fit inserts on preallocated pages. Median times were 238 and 200 ns for the native loop with known offsets, 1,181 and 1,128 ns for the checked Python prototype, and 1,946 and 1,966 ns for the checked-in implementation. Each median summarizes nine trials of 16,384 calls on the i7-10750H. The prototype passed all 11 tests. The local report `explanations/009-linux-insert-targets.md` includes the script, trial ranges, assumptions and throughput ratios. Run its script twice from the repository root with `PYTHONPATH=. python3 /tmp/page_insert_targets.py`.

**Next commit.** Kill checkpoint workers around replacement.

**Continuation checkpoint.** The signed commit introducing benchmark 010 begins the 50-code-line workflow. Run `PYTHONPATH=. python3 bench/header_perf.py` for the checked-header comparison. The current reader reached 104.3% of the practical comparison's throughput. Reproduce subsequent measurements from [the per-commit ledger](BENCHMARKS.md). Finish the six stages and acceptance checks in DESIGN.md before declaring the project complete.

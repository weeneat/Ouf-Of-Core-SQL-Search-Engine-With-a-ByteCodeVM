# Out-of-Core SQL & Search Engine

## From a 4 KiB page to a ranked SQL result

A client inserts a log line. The process dies. Another client reopens the database and searches for `outage`. For that search to work, the row, the timestamp index and the text index must agree about what committed. And the engine has to find the answer when the file is much larger than its cache.

That is the problem connecting the 119 commits in this guide. The project started with the byte order of a single integer. It ended with a SQL compiler, a register virtual machine, and a test that checked every page pair after 103 deliberately killed writers.

**How to read the history.** The numbered entries follow `git log --reverse` on `main` through [`d154c22`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d154c22590795ba1b99bc40584243dd67f2a9151). Each hash opens the original diff. The first progress entries numbered features, so their labels diverge from Git order early on. The short publication note at the end covers the commit that adds this guide.

Changes, tests and measurements come from the repository. The alternatives and their costs are engineering analysis from today’s perspective unless a comparison is explicitly identified as measured. The worked examples use the completed engine. This distinction matters when a later commit fixes a weakness in an earlier design.

## Reading map

| Commits | Chapter |
| --- | --- |
| 001–012 | [The first sixteen bytes](#the-first-sixteen-bytes) |
| 013–019 | [From one page to a file](#from-one-page-to-a-file) |
| 020–025 | [Keeping hot pages resident](#keeping-hot-pages-resident) |
| 026–037 | [When a write becomes durable](#when-a-write-becomes-durable) |
| 038–044 | [Long records and stable snapshots](#long-records-and-stable-snapshots) |
| 045–056 | [Row versions and space reuse](#row-versions-and-space-reuse) |
| 057–066 | [An ordered index that survives splits](#an-ordered-index-that-survives-splits) |
| 067–074 | [How a word becomes a ranked hit](#how-a-word-becomes-a-ranked-hit) |
| 075–081 | [From SQL characters to statements](#from-sql-characters-to-statements) |
| 082–089 | [From a typed row to three persistent structures](#from-a-typed-row-to-three-persistent-structures) |
| 090–095 | [A register machine before a compiler](#a-register-machine-before-a-compiler) |
| 096–100 | [Sorting with a finite memory budget](#sorting-with-a-finite-memory-budget) |
| 101–107 | [Compiling a query without changing its answer](#compiling-a-query-without-changing-its-answer) |
| 108–112 | [Making the memory claim testable](#making-the-memory-claim-testable) |
| 113–119 | [Failures discovered between layers](#failures-discovered-between-layers) |
| Review | [Measurements](#what-the-measurements-establish) · [Alternatives](#why-these-alternatives-have-different-costs) · [Diagnosis](#what-to-look-for-when-something-goes-wrong) · [Next experiments](#what-to-build-next) |

For a shorter first pass, read the worked examples in each chapter, then [follow the executed program](#the-query-that-changes-the-winner) and [choose a next experiment](#what-to-build-next). For a code review, start with `git show 7512474 -- pydb_vm/io_layer/wal.py tests/test_wal.py`. Check how the tests distinguish a valid page from a committed transaction.

## One row to follow

Run this example from the repository root on Linux with Python 3.10 or newer. It creates a fresh database and uses a separate process for each read after checkpointing. Keep the directory if you want to inspect the bytes.

```sh
dir=$(mktemp -d)
db="$dir/logs.db"
python3 -m pydb_vm sql "$db" <<'SQL'
CREATE TABLE logs (ts INT, cost FLOAT, body TEXT)
INSERT INTO logs VALUES (101, 0.1, 'mirror online')
INSERT INTO logs VALUES (140, 2.3, 'mirror outage outage')
INSERT INTO logs VALUES (205, 1.2, 'outage resolved')
SQL
python3 -m pydb_vm checkpoint "$db"
python3 -m pydb_vm sql "$db" "SELECT ts, score FROM logs WHERE MATCH(body,'outage') ORDER BY score DESC LIMIT 1"
python3 -m pydb_vm sql "$db" "SELECT ts, score FROM logs WHERE MATCH(body,'outage') AND ts > 150 ORDER BY score DESC LIMIT 1"
```

The first search returns **140** with a score near **0.59819**. Adding a timestamp condition makes **205** the winner at **0.49918**. If the optimizer takes the best hit too soon, the second query returns nothing. Keep that failure in mind as the index and VM take shape.

### The finished architecture

```text
CREATE or INSERT
  parser → SQL table → heap and index edits → private staged pages
                                               ↓
                                    page images + commit → sync WAL
                                               ↓
                              checkpoint → sync database → replace WAL

SELECT
  parser → bind columns → choose cursors and filters → instruction list
                                                             ├─ EXPLAIN
                                                             └─ VM → result rows
                                                                 ↓
                              heap scan, B+ tree range or BM25 postings
                                                                 ↓
                          snapshot → bounded page pool → WAL or database
```

The engine uses the Python standard library. It runs writes through transaction methods and compiles reads to instructions. Its SQL bytecode describes database operations. CPython’s own bytecode, visible with `dis`, describes how Python runs the implementation. They answer different performance questions.

A **page** is a numbered 4 KiB block. A **frame** is a pool slot holding a page in memory. A **slot** inside a data page locates one record. A **record ID** (RID) identifies that location. A **log sequence number** (LSN) orders changes. Mixing up these identifiers causes some of the most subtle bugs in the project.

## The first sixteen bytes

Related files · [`page.py`](pydb_vm/io_layer/page.py) · [`test_page.py`](tests/test_page.py)

**Why start with bytes?** A Python dictionary is easy to query, but its in-memory layout is a poor file contract. A process reopening a database needs fixed widths, byte order and a way to validate boundaries before it trusts an offset. All persistent database page types share a page ID and LSN in their first twelve bytes.

### Why 4096 is a legal starting boundary

The highest byte index is 4095. A boundary can point one past it. On an empty page the occupied payload interval is `[4096, 4096)`, which contains zero bytes. Adding `cat` moves the left boundary to 4093.

| Byte offsets | Meaning | Empty page 513 | After inserting `cat` |
| --- | --- | --- | --- |
| 0–3 | Unsigned page ID | `01 02 00 00` | unchanged |
| 4–11 | LSN | eight zero bytes | unchanged in this raw example |
| 12–13 | Start of payload area | `00 10` | `fd 0f` |
| 14–15 | Slot count | `00 00` | `01 00` |
| 16–19 | First slot | unused | `fd 0f 03 00` |
| 4093–4095 | Payload | unused | `63 61 74` |

The low byte comes first. So `00 10` means `0 + 16 × 256 = 4096` and `01 02 00 00` means `1 + 2 × 256 = 513`. `pack_into` writes fields into an existing buffer at a byte offset. Writing the header again changes that page’s metadata. Allocating the next page is a different operation, introduced in 016.

### 001 · [`67b98c7`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/67b98c7ccd882dec09f6f9c657a621937c4e284e) · Define and test the empty data page format

If another process opens this file tomorrow, how will it know where a row starts? The first commit fixed the unit of storage at 4,096 bytes and gave the first 16 a little-endian layout, `<IQHH`. `empty_page` writes into a zeroed `bytearray`. Comparing all 4,096 bytes against a literal fixture catches a mistake that a matching but equally wrong encoder and decoder could hide. The design and project brief also established the six acceptance stages.

### 002 · [`c09705d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/c09705d492acffcaede8f3f698a69d61a37235aa) · Document the standalone perf command

A line like `PAGE_HEADER.pack_into(...)` can cost more than the visible Python instructions suggest. The new performance workflow pairs CPython disassembly with repeated measurements and asks which work happens inside built-ins. It keeps test setup separate from engine timings. That distinction will matter again when one SQL instruction triggers thousands of page reads. This change set the reporting rules without changing engine behavior.

### 003 · [`8b6ab41`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/8b6ab415e167ccd479b7db38a4c74879972da1b6) · Read page headers and validate slot directory boundaries

`PageHeader` gives names to the four decoded fields, so callers can ask for `slot_count` without remembering a tuple index. The reader checks page length and the inequality `16 + 4 × slot_count ≤ record_start ≤ 4096`. A strict inequality would reject a perfectly full page. Tests cover equality, an impossible directory, a bad pointer and an LSN larger than 32 bits.

### 004 · [`8bb43e1`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/8bb43e1ebba71eb003ae074be8a6d282278f3616) · Keep résumé bullets current with verified project evidence

A timing divorced from its fixture is difficult to defend. This commit tied résumé claims to a revision, machine, repeat count and test result. The first recorded header read took a median 419 ns on a reused empty page. That says something about Python decoding. It gives no estimate of disk latency. The evidence ledger preserves those conditions alongside the shorter résumé claim.

### 005 · [`011a694`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/011a6943d9ebc05d22ee7ca25b1bce30f88de6cc) · Record header read timings across page occupancies

Would header lookup get slower as a page fills? The experiment held the operation fixed and varied occupancy from zero to 816 one-byte records. Each full-page record also needs four slot bytes, so `816 × 5 = 4080`. The warm medians were 416.8 and 432.4 ns with overlapping trial ranges. The implementation reads four fields and computes one bound. It never walks those 816 slots.

### 006 · [`79ab5a2`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/79ab5a269032003c090548e13eeabaa42106d2c8) · Insert variable-length records into slotted pages

`insert_record` computes both the new payload start and the end of the next slot before mutating the page. A fixed-width row array would waste space on short values. Here each record costs four bytes plus its actual length. A 4,076-byte first record fits exactly, an empty one still gets an identity, and a rejection one byte short leaves the original page byte-for-byte intact.

### 007 · [`37dcfad`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/37dcfad6f2917f6084752bcc6ba085e412107382) · Record insertion timings and peak allocation for slotted pages

The insertion benchmark preallocated its pages so creating and zeroing them stayed outside the timed operation. In nine warm trials the medians were 1.21 µs for 64 bytes and 1.43 µs for 4,076 bytes. A separate allocation trace peaked at 4,221 bytes for the large insert, excluding the existing page and payload. Timing alone would have missed that temporary allocation.

### 008 · [`3ef25f6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/3ef25f6c89c77bead08afb85b4560a9d4c108f1f) · Document the slotted page format and runnable example

The first runnable README connected page 513, the three bytes of `cat` and the returned slot zero. Its expected header put the data boundary at 4093. A reader could now reproduce the layout before a file pager existed. The same change documented co-authorship and reconciled earlier revision references, which explains why identifiers in old local reports can differ from the linked history.

### 009 · [`69c8bf4`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/69c8bf4041b6d118410026eb2df38ddacdf21974) · Compare ideal, practical and measured performance on Linux

How much speed was available without removing validation? Two CPU-pinned sessions compared the checked-in inserter, a checked Python prototype and a native loop given the offsets in advance. The prototype used 39–43% less time per exact-fit insert and passed the then-current 11 tests. The native loop skipped work. This commit recorded the comparison and its method. The faster Python variant remained experimental.

### 010 · [`29aceff`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/29aceff1ca14e6220a311ba2bad55056d2699cad) · Measure verified milestones against matched performance references

`bench.measure` standardized warm-up, shuffled trial order and medians. A checked alternative and a bare unpack gave the header reader two reference points. The reader achieved 104.3% of the checked alternative’s throughput in that run, a useful reminder that a practical estimate can be beaten. This is also where the project adopted the 50-added-code-line limit and a reproducible benchmark for each subsequent change.

### 011 · [`6414578`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/641457814c181a0d6a5012bfcdd7bcbaa0847067) · Read and validate a variable length record by slot

`read_record` computes the address of slot `i` directly, checks its range and copies the selected bytes. Locating a slot has constant cost in the number of records. Returning an owned result costs time and space proportional to the payload. A borrowed view could avoid the copy but would make the caller responsible for the page’s lifetime. The first round trip reads back `cat` at the returned slot.

### 012 · [`e209b7f`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/e209b7f4385082084fd01bd4fbee75ce67be4eca) · Check record ownership and malformed slots

The ownership test changes `cat` to `dog` in the original buffer after reading. The saved value must remain `cat`. Other cases cover negative and absent slots, impossible ranges and truncated input. The benchmark runner also gained a command-line interface and a fallback practical estimate from the third-fastest of nine trials. That estimate describes favorable runs of the current code. It cannot establish how fast a different implementation might be.

## From one page to a file

Related files · [`pager.py`](pydb_vm/io_layer/pager.py) · [`heap.py`](pydb_vm/io_layer/heap.py) · [`test_pager.py`](tests/test_pager.py)

**What makes a valid file?** Page 513 must start at `513 × 4096 = 2,101,248`. A file shorter than the end of that page may be truncated. A full page found there could still contain a different ID. The pager checks transfer length and the heap checks identity. Those checks catch different failures.

**A design alternative.** A memory mapping would let the process address file bytes directly. Explicit positional calls make short transfers, file growth and the engine’s own replacement decisions visible in tests. Both approaches can use the Linux page cache. The project does not use `O_DIRECT`.

### 013 · [`c232d36`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/c232d367d80a25b6488558bfc854fd7abecd7417) · Read complete pages at fixed offsets

A seek followed by a read shares mutable cursor state with other users of the same open file description. `os.pread` takes the byte address explicitly. In the short-read test, page 2 begins at 8192. An interruption leaves the address unchanged, then three returned bytes move the next request to 8195 for the remaining 4093 bytes. Early EOF raises an error instead of silently manufacturing a zero-filled tail.

### 014 · [`2e3f4e8`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/2e3f4e837ed4a345e90d36e0d4846f7bf1905f32) · Write complete pages at fixed offsets

`write_page` rejects a wrong-sized image before issuing I/O. Each successful `pwrite` advances by the count actually written. An interrupted call retries, and zero progress is an error because another identical iteration could spin forever. The tests overwrite the middle of three pages, verify both neighbors and check that the file cursor stays at 17. A completed write still needs a separate durability protocol.

### 015 · [`d490568`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d4905684e427183cb9323ac83aad0dec098b8435) · Serialize file writers with flock

Two writers can both read an old page and each overwrite the other’s work even when they use positional I/O correctly. `open_page_file` takes an exclusive advisory `flock` for a raw writer and closes the descriptor on exit. The test opens a second descriptor, observes a failed nonblocking lock attempt and still reads the page. A raw reader has no guarantee of a transaction-wide snapshot.

### 016 · [`0edccab`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/0edccab817799fd7b85ef768d4e75531d15fe4cc) · Allocate aligned pages across reopen

Under the writer lock, file length doubles as the allocator’s high-water mark. Dividing by 4096 gives the next page ID only when the remainder is zero. The tests reopen across allocations, reject an 8,193-byte file and roll back a failed append by truncating to the old size. This avoids a separately persisted counter. A process killed before cleanup cannot run that exception handler.

### 017 · [`a5cb2db`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/a5cb2db13b2412cc08f35f1382f7838b91623cc2) · Append records to a heap file

The first heap tries only its last page. That keeps the common append cheap and avoids searching old pages for holes. In the test, `cat` and an empty record share page zero. A 4,076-byte record then needs page one. Reopening recovers the earlier row. The limitation is easy to see if earlier pages contain free space or one value exceeds a page.

### 018 · [`819f7be`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/819f7bee57b7603af77e052136fc56996fa1bb62) · Scan heap records in physical order

`scan_records` iterates pages and then slots in physical order. A generator can return the first row before reading the last page, keeping just the current page and copied payload in use by the scan. The corruption test exploits that timing. Earlier records arrive successfully, then the scan rejects a page whose stored ID disagrees with its offset. Consumers can therefore receive a prefix before seeing an error.

### 019 · [`de99743`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/de997431c2e88dd1504e4e5937bbe06fde1d3100) · Insert and scan binary records from the CLI

A process boundary rules out accidentally reading the writer’s in-memory objects. The CLI accepts one hexadecimal record per line, trading twice as many text characters for unambiguous binary input, including embedded newlines. A second process reproduced the binary, empty and exact-fit records in order. Malformed hex reported its line number. This raw format later needed a guard against accidental writes into SQL databases.

## Keeping hot pages resident

Related files · [`pool.py`](pydb_vm/buffer/pool.py) · [`test_pool.py`](tests/test_pool.py)

**Trace a two-frame cache.** The clock below counts successful requests. A pin must be released after each step for this example.

| Request | Resident frames afterward | Reason |
| --- | --- | --- |
| 0 | 0 | First miss |
| 0 | 0 | Second touch gives page 0 an access history |
| 1 | 0, 1 | Last free frame |
| 2 | 0, 2 | Page 1 has only one touch and loses to page 0 |
| 0 | 0, 2 | Hit on a page retained across the scan |

A plain LRU would have evicted 0 at the fourth request. LRU-2 pays for extra history to protect repeatedly useful pages. A Clock policy could reduce bookkeeping, at the cost of less precise recency information. The tests establish the chosen behavior on explicit traces. They do not prove universal superiority.

### 020 · [`933ca92`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/933ca92fd2980f2f51413088f797c3306ce63274) · Pin pages in a bounded buffer pool

`BufferPool.pin` gives a borrower a scoped read-only view and increments a frame’s pin count. A `finally` block decrements the count even on an exception. Nested readers share the underlying allocation, which the test checks by identity. This first version refuses new pages at capacity. Enforcing that limit before selecting victims makes the memory contract testable independently of the policy.

### 021 · [`09cdba6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/09cdba6dc555aa47ca66026b22cc2ecc1a7b936b) · Choose unpinned LRU-2 victims

An ordinary least-recently-used cache can discard repeatedly visited pages during a long sequential scan. LRU-2 uses the second-most-recent access and gives one-touch frames lower priority. It skips pinned frames entirely. The initial selection scans the residents, so a miss can cost linear time in the frame count. Tests also ensure that a failed incoming read preserves the old residents.

### 022 · [`b9872ef`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/b9872ef6095a6a46a31cce1dee4b91e864e48de5) · Flush dirty frames before eviction

A writable pin marks its frame dirty. Eviction writes modified bytes back before reusing the slot, and an explicit flush refuses a pinned dirty frame whose contents may still be changing. In a one-frame pool the test recovers byte 42 after eviction and 99 after explicit flush. Deferring writes can combine changes, but it also makes eviction an operation that can fail.

### 023 · [`870bb59`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/870bb5970459b14c36dce2258dbfcbfae378eb3b) · Check log coverage before dirty writes

The optional `before_write` hook gives the log layer a chance to make a page recoverable before a data-file write. The test makes the hook fail, then makes the page write fail, then retries. Both failures leave the dirty victim available. The observed call order is the key evidence. At this stage the hook defines an interface for a future log, with a test double standing in for it.

### 024 · [`60228e1`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/60228e1036800e097e74f51d26326bb5f09174bf) · Track cold pages in access order

An ordered collection now tracks frames touched exactly once. An eviction can stop at the first unpinned cold entry, avoiding a full search on many sequential misses. The test pins the oldest such frame, forces other victims, then releases it and confirms it can be selected again. Maintaining the collection costs memory and updates. A pool of entirely hot frames still takes a linear scan.

### 025 · [`927b5fa`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/927b5fa71ce179db28c72d738e6aa916966e7c25) · Count cache hits and peak occupancy

Counters turn a replacement policy into something a workload can check. With two frames, the access sequence `0, 0, 1, 2, 0` produces two hits, three misses, one eviction and a peak of two frames. A failed read of page 3 leaves those counts unchanged. Counting only successful requests makes occupancy easy to audit, but failures need their own telemetry.

## When a write becomes durable

Related files · [`wal.py`](pydb_vm/io_layer/wal.py) · [`test_wal.py`](tests/test_wal.py) · [`test_wal_crash.py`](tests/test_wal_crash.py)

**The missing guarantee.** A single logical change can affect a heap page and two index pages. If the process overwrites them directly, a crash after the first write leaves three incompatible views. The write-ahead log (WAL) gives the whole group one publication boundary.

### A two-page log on paper

| Half-open byte range | Frame | Meaning |
| --- | --- | --- |
| `[0, 4116)` | `IMG1`, LSN 1 | First complete page image |
| `[4116, 8232)` | `IMG1`, LSN 2 | Second complete page image |
| `[8232, 8252)` | `CMT1`, LSN 3, count 2 | Both images form one committed group |

An image carries a 16-byte prefix, 4,096 payload bytes and four checksum bytes. A marker has no payload. A valid first image alone proves nothing about the second. A torn marker makes the whole group invisible. A complete frame with a bad checksum is an integrity error. Silently treating all corruption as a truncated tail could discard valid later commits.

After a complete marker reaches the file, the writer waits for `fsync` before returning. A client that loses its connection at that point can be uncertain whether the operation committed. Retrying an insert without a unique request ID can duplicate it. One of the most useful results of the crash test is the count of durable groups that never got an acknowledgment.

**Why full images?** A byte-range log could reduce writes for small edits, but replay would have to interpret changes against the correct prior page. Full images are expensive and straightforward to replay twice. Copy-on-write trees could publish a new root instead, shifting complexity to root selection and reclamation of pages still needed by readers.

### 026 · [`022f57a`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/022f57a761cd58b000efc7efb8c06815112820bd) · Encode and verify CRC32 log frames

Recovery needs to tell a saved page from the marker that commits it. The first write-ahead log (WAL) format gave both a 16-byte prefix and a trailing `CRC32` checksum. A full page image costs 4,116 bytes even for a tiny edit, but contains every byte needed to reconstruct the page. Tests round-tripped both record types and flipped bits in the tag, sequence number and checksum.

### 027 · [`269386d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/269386d799d127153e8fc818fa4bb427e9dd959a) · Read complete log frames by offset

What should happen when a crash leaves the last record one byte short? `read_frame_at` reads the prefix first, then requests exactly the remaining bytes for that record type. The extra read lets it handle 20-byte commit markers and full page images without reading ahead. Four truncations returned `None`, a damaged complete image raised `ValueError`, and the file cursor stayed at zero.

### 028 · [`3754461`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/3754461d2c8e152a6c5437ae0bbd9bed7e2cccf7) · Identify committed WAL boundaries

A valid checksum on each page still leaves a question about the transaction as a whole. `committed_transactions` counts images, checks that log sequence numbers (LSNs) increase and yields offsets only when the commit marker agrees with that count. Keeping offsets saves memory at the cost of rereading images later. Removing the final byte of the second marker hid that entire group. Restoring it exposed both.

### 029 · [`2db2ae8`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/2db2ae840c6ec3467e9aea61c96f02270eb41eda) · Reopen writers at the last commit

Appending past an abandoned page image could accidentally count it toward the next transaction. `WalWriter` now scans for the last complete commit, trims any unfinished suffix and syncs the shortened log. Opening a writer takes time proportional to the log length, but requires no separately maintained end pointer. Reopening a log with commit 8 followed by image 9 left exactly the bytes of commit 8.

### 030 · [`7512474`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/7512474d6910c1c17230186084072b74535cb470) · Sync page images before acknowledging commit

`WalWriter.commit` stamps copies of the pages with consecutive LSNs, appends a marker and waits for one `fsync` before returning. All images in this call share a single log sync. Opening the writer and checkpointing incur their own syncs. Two images of page 3 received LSNs 1 and 2 while the caller’s page stayed untouched. A later page ID mismatch forced the caller to reopen the writer before retrying.

### 031 · [`87b5afd`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/87b5afd07456c3e4f4d013239d7c8fc6aa13f0ae) · Replay verified page images

Replay could now rebuild a database from the log. The scanner checks each page’s embedded ID and LSN against its frame, then `replay` rereads a complete group and writes its images at their page offsets. The second pass lets replay hold one image at a time. Running replay twice on a committed pair and an uncommitted third page left an 8,192-byte file with LSN 2 on the second page.

### 032 · [`887ed91`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/887ed91d8e63ebc19bf7b37a8e0b5ec36be344a0) · Checkpoint durable pages before WAL replacement

A checkpoint can reclaim the log only once the database contains durable copies of its pages. `checkpoint` syncs the database, writes and syncs a zero-page commit carrying the last LSN, replaces the log atomically and syncs the directory. The small remaining file preserves sequence numbers across restarts. An injected database sync failure left the original log intact. Retrying preserved LSN 2 and the next commit reached 4.

### 033 · [`8ca6fa6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/8ca6fa62e5be5ec5b84f9bf3b919aa2c8f25ab79) · Persist the WAL name when opening a writer

A new log needs a durable name so recovery can find it after a restart. `open_wal` now syncs the parent directory before handing out a writer. Doing this on every open costs an extra system call even for existing logs and avoids a separate creation check. Raising an exception inside the context closed the descriptor, and reopening continued from commit 2 to commit 4.

### 034 · [`36fa1a9`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/36fa1a948a8f347207e9d0aedaad4d9d7ad59c8e) · Kill writers at three commit boundaries

An ordinary exception lets Python run cleanup code that a dead writer never reaches. A forked child now receives `SIGKILL` after its first page image, seven bytes into the commit marker, or after the commit has synced. These precise interruption points make the cases reproducible but leave other timings unexplored. Replay recovered only the original page in the first two cases and all three pages in the last.

### 035 · [`edf7251`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/edf7251becef38f693d30e3cc134f5e3d4471f9e) · Kill checkpoint workers around replacement

During checkpointing, responsibility for recovery shifts from the old log to the synced database. A child died immediately after writing the first database page in one test and just after `os.replace` in another. Repeating the checkpoint recovered LSN 3 and both expected page images in each case. Killing a process exercises interrupted control flow while leaving the kernel’s file cache intact, so power loss remains a separate question.

### 036 · [`85124d5`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/85124d51c7de44b1ebaf7ebdabd2190c970f4574) · Share a deterministic WAL crash injector

A crash check can give false confidence if a bug makes the child exit before the intended interruption. The shared `run_killed` helper waits for the child and requires the exact exit status for `SIGKILL`. Passing a writer and arbitrary page pairs through `fork` made the same injection points reusable in a larger workload, at the cost of platform portability. Both commit and checkpoint tests used the helper.

### 037 · [`2d16b3f`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/2d16b3f0bdcfea95ef91a4251dfcf385e027bcae) · Verify ten thousand transactions under SIGKILL

Seed 513 produced 103 `SIGKILL` interruptions across 10,000 two-page transactions. Each pair carried the same random payload, allowing a check of both pages after checkpoint. All 9,897 acknowledged groups survived, as did 38 synced groups whose children died before reporting success. The other 65 left neither page visible. Using fresh page IDs makes a partial write easy to spot but leaves repeated overwrites for separate tests.

## Long records and stable snapshots

Related files · [`overflow.py`](pydb_vm/io_layer/overflow.py) · [`snapshot.py`](pydb_vm/io_layer/snapshot.py) · [`database.py`](pydb_vm/database.py) · [`test_snapshot.py`](tests/test_snapshot.py)

**Why these features arrived together.** Long values span many pages. A writer must be able to build the entire chain privately, and a reader must never follow half of an old chain into half of a new one. Both problems depend on resolving each page number against a particular version.

A snapshot of an uncheckpointed database reads the main file plus the newest committed image of each page inside its chosen WAL prefix. A transaction checks its private versions first, then falls back to that view. A repeated update changes a single staged image. Only a successful commit publishes the group.

| Operation | Database file | WAL | Separate writer file |
| --- | --- | --- | --- |
| Open a snapshot | Shared for the whole view | Shared while building the page map after 113 | None |
| Stage a transaction | Shared through the transaction | Exclusive during writer startup after 113, shared while building its base view | Exclusive through the transaction |
| Commit | Still shared | Exclusive through append and sync | Still exclusive |
| Checkpoint | Exclusive until complete | Replay, then replace the file | Database exclusion already blocks transactions |

This table describes the final lock order. Checksums identify damaged frames. Locks control who can change the bytes being checked. The two mechanisms do different jobs. A long-lived reader permits new commits but delays checkpoints, so the log and the cost of opening later snapshots can grow.

### 038 · [`2e30f64`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/2e30f6418926a745a3d44a85a2ebb1e3a282317a) · Encode linked overflow chunks

Long records need somewhere to put bytes that exceed a slotted page. An `OVF1` page devotes 26 bytes to its identity, LSN, type, next link and length, leaving 4,070 payload bytes. A wide link can represent `2**32` as the end marker and still point to every 32-bit page ID. Tests accepted a full chunk and a one-byte tail while rejecting a self-link and a short intermediate chunk.

### 039 · [`49b2a2b`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/49b2a2befb82e6dc3f3237b1a2a3175a225120f9) · Validate overflow chains while streaming

A chain of individually valid overflow pages can still loop forever. `chain_chunks` tracks visited page IDs and checks each chunk against the remaining byte count before yielding it. The set grows by one entry per page, a memory cost that buys early cycle detection. Tests reconstructed a 4,071-byte record and rejected a loop, a link to page 7 in a two-page view and several inconsistent totals.

### 040 · [`0667416`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/06674160a02b011d197c0fc9ffeae5f1815df012) · Index a committed snapshot on disk

To read an earlier database state, `Snapshot` scans only commits within a supplied WAL boundary. It stores the latest visible image offset at `page_id * 8` in a sparse temporary file. This avoids a Python dictionary entry per modified page at the cost of extra file reads. Even after a second commit updated page 0 and added page 1, the earlier boundary still showed one page with its original image.

### 041 · [`4a2c4c9`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/4a2c4c91c2d9170e0ce533d90cb6186fa8f02715) · Stage private page versions on disk

While a transaction is open, a writer needs to see its own edits and other readers need the previous page. `Transaction` keeps a private staging file and stores each offset plus one in a second file. Zero can then mean “read the base snapshot.” Each lookup costs an extra read. Writing 30 and then 31 to the same byte used just 4,096 staged bytes, and the base still returned zero.

### 042 · [`9393acc`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/9393acc869806cf531765c5e43dee2e0f82ee508) · Stream allocated pages to the WAL

New pages now follow the same commit path as edits. `allocate` takes the next page number and stages an empty page, rolling back the count if staging fails. `images` rereads the staging file one page at a time, trading a sequential pass for bounded memory during publication. Allocating pages 0 and 1 produced a single commit at LSN 3, and a fresh snapshot counted two pages with LSN 2 on page 1.

### 043 · [`2d55921`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/2d559219733fbd7e6cd17ab8d4301f3d8d6ffccc) · Open read snapshots under shared locks

`Database.snapshot` holds a shared lock on the database for the reader’s lifetime, keeping the underlying pages stable at the cost of delaying checkpoints. It briefly locks the WAL to capture its length. At this stage the lock ended before the scan, leaving a race with log repair addressed in 113. An empty temporary log let the test open a legacy database that had no WAL.

### 044 · [`9861a0b`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/9861a0b8299ecde5cf25036d62f93f0a252b5c18) · Publish transactions under a single writer lock

Two writers using the same base snapshot could allocate the same next page. An exclusive `flock` on a separate `.writer` file serializes transactions while readers retain shared database locks. This limits write concurrency and lets a reader stay open through a commit. That reader still saw one unchanged page. After another transaction aborted and a checkpoint ran, the next reader saw two pages, with the committed byte set to 97.

## Row versions and space reuse

Related files · [`heap_row.py`](pydb_vm/io_layer/heap_row.py) · [`table.py`](pydb_vm/io_layer/table.py) · [`test_table.py`](tests/test_table.py)

**How can deletion preserve an older read?** The heap stores an insertion version and a deletion version in each typed row. For a live version the read rule is `xmin ≤ visible_version` and either `xmax = 0` or `visible_version < xmax`. A deletion compacts the new page and leaves a marker. The old reader obtains the old page image through its snapshot. It could never reconstruct the original payload from the marker alone.

| Layout | Capacity or overhead | Practical consequence |
| --- | --- | --- |
| Raw slotted record | `4096 − 16 − 4 = 4076` bytes maximum | A teaching format for the raw CLI |
| Versioned inline record | `4076 − 16 = 4060` bytes maximum | The SQL encoding must also fit inside this budget |
| Overflow pointer | 16 version bytes, 12 reference bytes, 4 slot bytes | The reference stores the first chunk’s page ID and the total payload length |
| Overflow chunk | `4096 − 26 = 4070` bytes | A 9,000-byte value needs three pages containing 4,070, 4,070 and 860 bytes |

**A change in architecture.** The pool’s dirty-page hook from 023 remains a useful low-level facility. SQL uses the shared pool for snapshot reads. Its writer stages private images in temporary files and publishes them through the WAL. A checkpoint installs them in the main database. Explaining SQL commits as dirty-frame eviction would miss this change.

### 045 · [`2b70eea`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/2b70eea2ef86bda80d4af4d9ce63969796043e22) · Tag heap rows without widening slots

A binary record can start with any bytes, including the same `OVF1` tag used for overflow pages. The heap encodes the row type in the high bits of the slot’s length field. Twelve bits still cover every payload that fits a slotted 4 KiB page. The slot stays four bytes wide, though typed readers must mask the length. Tests distinguished raw and versioned records containing the same `OVF1` bytes.

### 046 · [`d4a1cd6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d4a1cd63a067cd874179044484eb526602e37be8) · Check visibility against row lifetimes

A reader needs to know when a row starts and stops being visible. `row_at` compares its creation and deletion versions, `xmin` and `xmax`, with the reader’s LSN or the writer’s own transaction ID. These two 64-bit fields consume 16 bytes per versioned row and let the reader skip invisible overflow chains. A row born at 2 and deleted at 7 appeared at 2 and 6. It was invisible at 1 and 7.

### 047 · [`3c8ac29`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/3c8ac29eeea0de95553a9ba7af7f0a9796a9d914) · Validate heap directory links

A heap needs a way to locate its data pages as other structures grow in the same file. Each directory page reserves six bytes per entry for a page ID and free-byte count. Requiring the next directory ID to increase prevents cycles without a visited set, but constrains where new directories can go. The test accepted an empty `HRT1` root and rejected a link back to itself.

### 048 · [`dabc018`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/dabc0184ce8eddd04f76c27762b37880eb59272a) · Create persistent heap directories

The durable handle for a heap is now one root page number. `Heap.create` allocates and initializes that page inside the transaction. Later, `directories` reads and validates one link at a time through the caller’s view. An empty heap costs a whole page up front, but the caller can reopen it without reconstructing a page list. A fresh snapshot followed the saved root and found zero entries.

### 049 · [`343b76e`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/343b76e4e8b114af65c59ab08c47f1812c09b3d8) · Track available space by heap page

In the low-level directory test, a 4,071-byte raw record and its slot leave just five free bytes. The test’s next two-byte record needed six with its slot, so it went to page 2. A one-byte record then fit exactly back on page 1. `_space` finds such gaps by scanning directory entries for the first sufficient free count. This avoids reading every data page, though the search still grows with the directory.

### 050 · [`a0b93c5`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/a0b93c50d901a6a86c3fffdb359edb321defc2cd) · Append and scan versioned rows

`Heap.append` now puts a transaction stamp before an inline payload and returns its page and slot. That gives `scan` a stable location to return alongside each visible row, at the cost of reducing inline capacity to 4,060 bytes. The writer immediately read back a binary value starting with a zero byte. A later aborted append left only the original value and location visible in a fresh snapshot.

### 051 · [`3ae5a8d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/3ae5a8d717ef2f05509581dcc85af4d3a7f9b313) · Round trip long rows across overflow pages

For a row beyond the inline limit, `append` now writes linked chunks and leaves the first page ID and total length alongside the version stamp. A failed mutation disqualifies the whole transaction from committing, even if the caller catches the exception. Reading a long row still assembles it in memory. A 10,240-byte payload spanning three overflow pages survived checkpointing and came back byte for byte.

### 052 · [`ec9a451`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/ec9a4516b29d017f72e484b6aea5695a28ebd53d) · Recycle overflow pages with a free list

Releasing an overflow page can save a future allocation. Each heap now keeps a free-list head in its root and uses the released page itself to hold the next link. The `HFR1` tag helps catch an invalid head before reuse. This saves a search through the file but ties reclaimed capacity to one heap. Reserving, releasing and reserving again returned the same page ID with just two pages allocated overall.

### 053 · [`0dab449`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/0dab449103bbc87ef9b623e02d6a63f8a0abe89a) · Compact rows while preserving slot numbers

Removing a slot would renumber the rows after it and invalidate their saved locations. `tombstone` rebuilds the page in slot order, replacing the deleted payload with a marker and packing the survivors together. The rewrite costs a page copy and leaves the original slot occupied. Deleting a 1,000-byte payload kept versions 2 and 7 in slot 0, while slot 1 still returned `keep`.

### 054 · [`c26587f`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/c26587fc357a931323b6739a484b1ba3aeb983c4) · Reclaim inline and overflow space on deletion

Deleting by record ID now connects compaction to space reuse. `Heap.delete` searches the directory for the owning page, returns any overflow chain to the free list and records the new free-byte count. The search costs more than a direct `get` but locates the exact metadata to update. A replacement 1,900-byte row fit on the same page, its neighbor remained readable and the deleted ID raised `KeyError`.

### 055 · [`5b4cc85`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/5b4cc85a772397b426cbfa3a41e91538c15af661) · Preserve snapshot reads across page reuse

Can an old reader still follow an overflow link once the writer has reused the page? A test held a snapshot open while a transaction replaced a 9,000-byte row without increasing `page_count`. The reader’s WAL offsets still led to the original bytes. A new snapshot saw only the replacement, which survived checkpointing. Retaining those old images delays log reclamation until the reader finishes.

### 056 · [`c583715`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/c5837153b8a3d725db5005bb9cbe7e620fc0d3a1) · Share bounded frames across snapshot reads

Two snapshots can request the same page number and need different bytes. `Database` now shares a bounded pool keyed by file identity, timestamps, snapshot LSN and page ID. Returning a `bytearray` copy costs 4 KiB per read and keeps caller edits out of cached frames. With one frame, the test recorded two hits, three misses and two evictions, including a hit from a second snapshot of the same version.

## An ordered index that survives splits

Related files · [`node.py`](pydb_vm/index/node.py) · [`btree.py`](pydb_vm/index/btree.py) · [`test_btree.py`](tests/test_btree.py)

**Why a B+ tree?** A hash index can answer equality queries efficiently. A timestamp range needs order. One tree descent reaches the first candidate, then linked leaves supply the rest. A sorted array also supports range search, but maintaining it across arbitrary insertions can move much more data than splitting a page.

### A split that can lose a duplicate

Imagine a node capacity of three. Insert `(2,1)`, `(5,2)`, `(5,8)` and `(9,3)`. Each pair is a key and a RID. After splitting, the two leaves begin at `(2,1)` and `(5,8)`. The parent stores each child’s minimum pair and its page ID.

```text
                            root
                (2,1) ↙             ↘ (5,8)
        [(2,1), (5,2)]      ⇄      [(5,8), (9,3)]
```

Looking up key 5 starts with `(5,0)`. It belongs to the left route, and the scan continues into the right leaf. A descent that jumps directly to the second 5 can return a plausible but incomplete result. Now remove `(2,1)`. The left leaf falls below the minimum of two entries. All three remaining pairs fit in one leaf, so the tree can merge them and collapse the root.

### 057 · [`16e35d3`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/16e35d3240b8a6710652c4a4c84ba771fd6184c7) · Encode and validate B+ tree nodes

Two logs can share a timestamp. Ordering each leaf by `(key, record_id)` gives both rows a distinct position. Each pair takes 16 bytes, and a branch adds four bytes for a child page ID. A common capacity of 203 entries fits the wider branch layout but wastes some leaf space. The first tests round-tripped both layouts and caught a leaf whose keys ran backwards.

### 058 · [`92782d8`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/92782d8457b8fd09f5130e4727aaf83c4dbbd0f8) · Open persistent B+ tree metadata

A tree can grow a new root, so an application needs a stable way to find it. Opening `BPlusTree` now costs one metadata read to recover the current root, capacity and free-list head. The reader also checks that each node names its physical page. In the test, page 1 held a perfectly readable leaf stamped with ID 3. The reader rejected it.

### 059 · [`e218f81`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/e218f810cd56d039d73ec8289bc1fe5e6a5092d8) · Create empty disk B+ trees

What should a search find in an empty tree? `BPlusTree.create` allocates a real leaf with zero entries and writes its ID to a separate metadata page. That costs two pages up front, but even the first lookup can follow an ordinary root pointer. A second tree object used the same open file and recovered both the empty leaf and the configured capacity of three.

### 060 · [`052c245`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/052c245787b3e17b53d07d98465f26badec53534) · Seek duplicate keys across linked leaves

Key 5 sat on both sides of a leaf boundary. A search that started at the second leaf would quietly miss a row. Since record IDs are unsigned, seeking `(5, 0)` starts early enough to find every match. Following sibling links can cost an extra page read but saves another descent through the root. Both the point lookup and a wider range found IDs 2 and 8.

### 061 · [`06c7f65`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/06c7f65df7c2b273a8948b872bc9f19e6d08a51b) · Split overflowing B+ tree nodes

Splitting a leaf affects a third page when the old leaf already has a successor. After moving the upper half into a new page, `_split` checks and rewrites that successor’s back pointer. This extra write keeps the chain traversable in both directions. With four entries and a capacity of three, the test found two entries per half and confirmed that the old successor pointed back to the new page.

### 062 · [`24408db`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/24408dbaa04bad168513e61816ee7c682cb5948a) · Propagate B+ tree splits to the root

A split gives the parent another child to route to, and the parent itself can overflow. `insert` keeps the descent path in memory and walks back up, stopping when the parent’s route stays unchanged. This saves another search at the cost of retaining one node per level. After 50 inserts across five keys, the reopened tree matched a sorted reference and the original tree rejected an exact duplicate.

### 063 · [`1ce4ac7`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/1ce4ac7707ec82e8151f64e565c2380a2e9fa3dd) · Reuse released B+ tree pages

Repeated growth and shrinkage could leave detached nodes scattered through the file. Each released page now carries a `BPF1` tag and the ID of the previous free page. Updating the tree’s metadata on each push and pop costs a metadata change, but finding a reusable node takes no file scan. After reopening, the allocator returned two released IDs in reverse order and the free list was empty.

### 064 · [`4cd061d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/4cd061db2adf78b25ee810dde0af6d8d74ae4b22) · Merge and redistribute short B+ tree nodes

When one leaf falls below half capacity, its neighbor may have room for all its entries. `_rebalance` combines the two sorted lists and either merges them or divides the entries evenly. Merging frees a page but removes a route from the parent, which can itself become underfull. At capacity three, the tests merged three entries and redistributed four, checking the new right-hand separator.

### 065 · [`485ce64`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/485ce649cc14ffa257ddc9cec5e938c6f83588d7) · Delete B+ tree entries and collapse roots

Removing a single `(key, record_id)` can change the smallest key in several ancestors. Deletion repairs those routes and promotes the only child of a redundant root, saving a page read on future searches at the cost of updating metadata. A test deleted all 79 pairs, retried each deletion to check for a miss, and compared a full scan with the remaining pairs after each removal. After reopening, the empty root accepted a new pair.

### 066 · [`82b18d2`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/82b18d2e6ee79654615b1e326fadbb6d0b547f96) · Verify randomized B+ tree updates

A correct answer to one lookup can hide a broken sibling link. Using `Random(513)` made a sequence of 900 update attempts reproducible across capacities three, four and five. After each attempt, a reference set supplied the expected point and range results. The more expensive structural walk ran once per final tree, checking occupancy, routing keys, equal leaf depth and both directions of the leaf chain.

## How a word becomes a ranked hit

Related files · [`bm25.py`](pydb_vm/index/bm25.py) · [`text.py`](pydb_vm/index/text.py) · [`test_text.py`](tests/test_text.py)

**Follow the two occurrences of `outage` in row 140.** A posting is one document ID plus the number of times that term occurs there. The dictionary narrows the search to a term ID. The postings tree finds matching document IDs and counts. A third tree supplies document lengths. This separation lets the engine rank a simple top-K query before fetching any large bodies.

### Reconstruct the scores

The three sample documents have lengths 2, 3 and 2 tokens. For `outage`, two documents match. Average document length is `7/3`, and the term’s inverse document frequency is `ln(1 + (3 − 2 + 0.5) / (2 + 0.5)) = ln(1.6)`. For a query containing the word once, the implementation uses the following expression.

```text
score = ln(1.6) × tf × 2.2 / (tf + 1.2 × (0.25 + 0.75 × length / (7/3)))
```

| Timestamp | Term frequency | Document length | Score |
| ---: | ---: | ---: | ---: |
| 101 | 0 | 2 | No posting |
| 140 | 2 | 3 | 0.598186 |
| 205 | 1 | 2 | 0.499176 |

Twice as many occurrences do not double the score. Repetition has diminishing returns, and a longer document gets a length adjustment. Repeated query terms multiply their contributions. Posting lists carry frequencies only, so a phrase query asking whether two words occur next to each other would need positional information or a verification scan.

### 067 · [`d82007d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d82007dab2002865b1994673686303be21ae618e) · Tokenize Unicode words and score BM25 terms

Text search needed consistent rules for deciding which words match and how much they count. Unicode `casefold()` brings `Straße` and `STRASSE` together, while splitting on punctuation and underscores breaks identifiers like `β_2` into two tokens. BM25 gives repeated occurrences diminishing weight. For a term present in two of three documents, the test checked the inverse frequency against `log(1.6)` and the score against a hand calculation.

### 068 · [`5bde5b6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/5bde5b6c67e26b8fbbbd01ef6913f25f2fce69a3) · Persist full-text index metadata

A search index needs several access paths. A heap holds variable-length words, while separate B+ trees organize the dictionary, postings and document lengths. The `TXT1` metadata page records their locations and corpus totals. Opening the index now requires reading several pages, but callers only have to remember one ID. A fresh snapshot used that ID to open the new index and read a document count of zero.

### 069 · [`f440375`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/f4403758d1462f8b2795346e39830c585283252d) · Resolve exact terms through a persistent dictionary

A word can exceed a page, yet the tree takes a fixed-width integer key. `_resolve` uses an eight-byte BLAKE2b digest to locate candidates, then checks their complete UTF-8 bytes in the heap. That extra fetch matters when hashes collide. A test forced every digest to zero and still distinguished `alpha`, a 6,000-byte Greek word stored across pages, and an absent term.

### 070 · [`d8dae02`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d8dae02476f23642f49d84ca41778cb6af391aec) · Index document lengths and term frequencies

Writing one posting for every occurrence would duplicate document IDs throughout the index. `Counter` holds the distinct terms of one document in memory so each gets a single posting. A 32-bit term ID, 64-bit document ID and 32-bit frequency fit one tree pair, setting a ceiling on each count. The test indexed an empty document and `tea Tea coffee` at opposite ends of the ID range and rejected a duplicate ID.

### 071 · [`f09140c`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/f09140c81b3a71c4b40b537197a10511d0ad9648) · Stream postings in document ID order

The packed layout puts all postings for one term in a contiguous key range. `_postings` reconstructs the document ID from bits in both halves of the pair, trading some arithmetic for an ordered stream that needs no separate sort. Although document `2**63` was inserted first, looking up `Tea` returned document 7 with two occurrences before the larger ID with one. An unknown word yielded no entries.

### 072 · [`3f63a91`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/3f63a91c74269532fc238c33e7d52ad66d02539d) · Rank top K documents with BM25

A common query term may match most of the corpus. The ranker counts its postings once to compute document frequency, then reads them again to score hits. That second pass lets `heapq.merge` bring each document’s contributions together without collecting every match in memory. `nsmallest` retains up to K winners. For `tea tea coffee`, the hand-scored top two were documents 5 and 3. A separate tie favored the smaller ID.

### 073 · [`951fc8e`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/951fc8ee1fb8826a16c0ec59d327e9412f80ee2d) · Publish text documents in checkpointed batches

With one transaction per import, a duplicate in the final document could undo all previous work. `ingest` now takes up to 128 documents at a time by default, commits each group and checkpoints it. More frequent syncs buy a smaller rollback boundary. With a batch size of two, a duplicate in the second group left the document count at two and no posting for the failed group’s new word.

### 074 · [`4f89e48`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/4f89e48502170cc3d0665a7718e0320108aa2c1e) · Create and query text indexes from the CLI

The text index could now survive a complete change of process. `text_cli create` prints the metadata ID, which callers must save for later imports and queries. Passing that ID explicitly allows several indexes in a file without a naming catalog. The integration test ran three Python processes, piped in the JSON pair `[7, "tea"]`, checked that one document loaded, and recovered ID 7 from the ranked output.

## From SQL characters to statements

Related files · [`lexer.py`](pydb_vm/sql/lexer.py) · [`parser.py`](pydb_vm/sql/parser.py) · [`test_sql_parser.py`](tests/test_sql_parser.py)

**When can we reject a query?** The lexer recognizes characters, the parser establishes structure, and the binder later resolves names against a schema. The query `SELECT missing FROM logs` has valid syntax. Rejecting it at the parsing stage would require the parser to open the database. Keeping those stages separate lets the tests check escaping, grammar and column resolution independently.

A parser generator would be attractive for a larger grammar. With a small, explicit subset, recursive descent fits the standard-library constraint and makes token consumption easy to follow. Its cost appears when adding precedence, parentheses or nested queries. The current flat conjunction of predicates cannot express arbitrary Boolean trees.

### 075 · [`1c14abb`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/1c14abbd28707981f92fcb9c03fea5fe1207eabf) · Tokenize SQL identifiers and literals

SQL gives the same letters different meanings inside and outside quotes. The lexer lowercases unquoted tokens and preserves quoted text until the parser can interpret escaped apostrophes. Requiring `match` at the current offset catches an unrecognized character immediately, though the grammar limits unquoted names to ASCII. In one test, `X.y` became two lowercase names separated by a dot while `'IT''s ☃'` retained its spelling.

### 076 · [`f78d2a8`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/f78d2a818a7aee118241109a08682a30e19907c4) · Read comma separated SQL names

Column lists and value lists share a small grammatical rule. After the first item, every comma promises one more. The parser’s `listed` method takes a function that reads one item and uses one token of lookahead to decide when to stop. That keeps the rule reusable, with empty lists excluded by construction. Reading `A, B, c` produced three lowercase names, and `name` rejected the reserved word `from`.

### 077 · [`a456502`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/a456502d3b2a1d51d1b86758077a1b3dc7a47625) · Parse CREATE TABLE schemas

The first complete statement produced a frozen `Create` object with columns in declaration order. Mapping `INTEGER` to `int` and `REAL` to `float` gives later storage code three canonical types to handle, at the cost of losing the original spelling. Parsing stops after one statement. Tests caught duplicate names differing only in case, an unsupported Boolean column and a second command appended after the terminator.

### 078 · [`19621c3`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/19621c3648838a1cb4041076c27d7c316e666dab) · Parse INSERT rows with typed literals

An `INSERT` has to distinguish a number from text that happens to look numeric. The parser now decodes one tuple of literals, preserving empty strings and turning doubled apostrophes into one. Restricting each value to a literal keeps expression evaluation out of this step. The test converted `.2e2` to `20.0` and rejected both `1 + 2` and `1e999`, which would overflow to infinity.

### 079 · [`34ee86e`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/34ee86e41556cd95bad0f1de99e5e9c57bfaeafa) · Parse SELECT projections and EXPLAIN

The parser could now describe which columns a reader wanted. A frozen `Select` preserves projection order and optional table qualifiers, with an `explain` flag that lets both query forms share one grammar. Resolving names against the actual schema must wait for a later step. The parser preserved `logs.ts` alongside `msg`, accepted a lone wildcard and rejected a projection that mixed `*` with explicit names.

### 080 · [`81175a2`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/81175a248643f2dcffef9bd05bf7f62c680c7240) · Parse comparisons and MATCH predicates

In `ts BETWEEN 3 AND 9 AND ms <> .5`, the two occurrences of `AND` do different jobs. The range parser consumes the first before the outer loop looks for another predicate. This supports a flat list of conjunctions and leaves `OR` outside the grammar. A test appended `MATCH(msg, 'Core Dump')`, verified all three predicates in order and checked that the comparison became `!=`.

### 081 · [`abb5b8d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/abb5b8da182668164a9cb440594e9cd438a49c2f) · Parse joins and ordered result limits

Joining two tables introduced another place where column names can appear. The parser records the second table and both sides of the equality in a single `join` tuple. That compact representation covers one equijoin and leaves chained joins out of scope. A parse preserved `MATCH` on the second table, descending score order and a limit of ten. The later compiler accepts `MATCH` on the first table only, so this parser test alone cannot establish executability. Separate checks accepted zero and rejected fractional, quoted and negative limits.

## From a typed row to three persistent structures

Related files · [`row.py`](pydb_vm/sql/row.py) · [`storage.py`](pydb_vm/sql/storage.py) · [`test_sql_storage.py`](tests/test_sql_storage.py)

**A real row, byte by byte.** In a fresh run of the opening example at `d154c22`, page 0 held the catalog root. The `logs` heap root was 2, its timestamp tree metadata was 3 and its text index metadata was 5. The row for timestamp 140 lived on data page 13 in slot 1. These are observed allocation choices. Applications should look them up in the catalog.

| Location | Bytes or value | Interpretation |
| --- | --- | --- |
| Page 13, bytes 20–23 | `97 0f 38 10` | Slot 1 starts at offset `0x0f97 = 3991`. The second word is `0x1038`, an inline tag `0x1000` plus 56 bytes. |
| Record bytes 0–15 | `19 00 00 00 00 00 00 00` then eight zeros | Birth version 25, no death version |
| Record bytes 16–23 | `8c 00 00 00 00 00 00 00` | Signed integer 140 |
| Record bytes 24–31 | `66 66 66 66 66 66 02 40` | Little-endian double 2.3 |
| Record bytes 32–35 | `14 00 00 00` | The next 20 bytes are UTF-8 text |
| Record bytes 36–55 | `mirror outage outage` | The text column that supplied two occurrences |

The SQL RID is `(13 << 16) | 1 = 851969`. The integer tree held `(140, 851969)`. The posting stream for `outage` was `[(851969, 2), (851970, 1)]`, with lengths 3 and 2. The text dictionary packs its own heap addresses as `(page << 32) | slot`. Decoding every stored integer with SQL’s 16-bit slot convention would be wrong.

**Three clocks for one row.** The four statements committed at LSNs 14, 24, 34 and 44. The insert of 140 began with transaction ID 25. Its row retained that birth version. Inserting 205 rewrote the same page, giving page 13 an image LSN of 35. The resulting snapshot observed commit 44. This is why the row stamp, the page stamp and the reader’s boundary can all differ. Checkpointing left a 61,440-byte database and a 20-byte WAL anchor in this run.

### 082 · [`b88bcc7`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/b88bcc73d1655f5811ce277cd3bbf8c200542714) · Encode typed SQL values

An ordered schema lets rows omit column names and type tags. `encode` writes signed integers and finite doubles in eight bytes each, followed in the test row by a four-byte text length and UTF-8 payload. Readers must know the schema to interpret those bytes. Comparing the exact encoding of `(-24, 1, "café")` with `struct.pack` confirmed that four characters occupied five bytes and the numeric cost became a double.

### 083 · [`b65c0a1`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/b65c0a1a2232490d3a82fdc61eb51cf1b5d9b8a8) · Decode rows against SQL column types

A damaged length field can shift every column that follows it. `decode` checks remaining bytes before each fixed-width read, checks the end of each text field and requires the last field to consume the row exactly. This catches stray data but rules out silently appending new fields. The test round-tripped the lowest signed 64-bit integer and a snowman, then rejected every truncated prefix of that row.

### 084 · [`73fde06`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/73fde06c62e0985528505b0b3dc3ea95fa81b806) · Validate SQL catalog entries

Opening the wrong file as a SQL database could make ordinary heap records look like schema information. `_find` requires the first record in the heap rooted at page zero to contain `SQL1`. It then scans JSON entries by table name. A linear lookup keeps the catalog simple but grows with the table count. Tests rejected a heap missing the signature, duplicate columns, empty names and an unsupported type.

### 085 · [`31fc6fc`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/31fc6fcb8a6706fc2b1aa087b61ec3a5d590b5cf) · Create and reopen indexed SQL tables

Creating a table now gives it a heap and records the schema and index locations in the catalog. `Table.create` automatically allocates a B+ tree for every integer column and a text index for every text column. This makes both access paths available immediately and adds maintenance work to future inserts. After a checkpoint, the test reopened two tables and confirmed the float-only table had no indexes.

### 086 · [`d400d4b`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d400d4b4155e7288a81cd78242cae933ab7455ea) · Insert typed records and update all column indexes

To let every index point back to the same row, `Table.insert` packs its heap page and slot into one integer with `(page << 16) | slot`. This avoids a separate ID lookup but makes the address depend on preserving slot numbers during compaction. A later snapshot recovered both a short row containing `café` and a row with 15,000 bytes of text through a scan and direct fetches.

### 087 · [`a9b692f`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/a9b692fc5d436d29320a81fb9a9d240ffe5ee739) · Expose integer range and ranked text cursors

A ranked search can decide which IDs win before fetching their text. `Table.range` reads each matching heap record. `rank` returns the best K scored IDs, and `scores` exposes every hit when filtering must come first. Keeping all hits eligible costs more downstream work. Tests preserved two rows with timestamp 4 and chose the smaller ID from two equally scored matches for `sky`.

### 088 · [`81e83a8`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/81e83a84d56cd0f87b2215b89d8ee2be2c36289b) · Verify SQL index rollback and snapshot isolation

What happens if the text index fails after the heap and integer index have changed? A test made `TextIndex.add` raise an I/O error and caught it inside the transaction. The failed mutation still prevented commit, sacrificing the entire transaction to keep all three structures consistent. Another test held an older snapshot across a successful insert. Both indexes hid that row from the old reader and exposed it to the new one.

### 089 · [`4238b80`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/4238b8015f3c1c7cd7bcbd6c8a6e547769667d3d) · Score full scans independently of text indexes

To check ranking without trusting the postings, `reference` scans the heap once and writes matching IDs, lengths and term counts to a temporary file. Replaying those records after computing corpus statistics trades temporary I/O for memory use independent of the number of matches. The scan shares tokenization and BM25 arithmetic with the index. On six rows, both paths returned identical results with a limit of two for repeated terms, ties, an absent term and an empty query.

## A register machine before a compiler

Related files · [`machine.py`](pydb_vm/vm/machine.py) · [`compiler.py`](pydb_vm/sql/compiler.py) · [`test_vm.py`](tests/test_vm.py)

**Why implement the interpreter first?** When a compiled query fails, the fault could be the instruction stream or the code executing it. A hand-written program gives the interpreter a test independent of the compiler. A direct tree walker would need less translation code. Flat instructions make it possible to inspect a loop, identify its input cursor and check exactly where a filter executes.

The VM’s registers are numbered entries in a Python dictionary. They can hold an iterator, a complete row or a scalar value. Some instructions install a new iterator. The `NEXT` instruction actually pulls a row through those earlier operations. Timing just the creation of an iterator misses most of its work.

### 090 · [`79661fb`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/79661fb22471b389e14248107f10eb6c6a785c75) · Dispatch register bytecode over a row cursor

The first VM could run a hand-written scan before a compiler existed. `OPEN_CURSOR` put an iterator in register 0, `NEXT` put one row in register 1, and `COLUMN` copied a field for `YIELD_ROW`. That added dispatch work per row but let the same short program handle any table length. A three-row test returned `3, 1, 2` in scan order and rejected an unknown opcode.

### 091 · [`f5e1fab`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/f5e1fab5b55e0e02884efb44649a6ffc31375d78) · Apply predicates and limits to lazy cursors

Once the VM could advance a cursor, it could also change which rows reached `NEXT`. Each `EVAL_PRED` wrapped the previous iterator in a generator, and `LIMIT` used `islice` to stop pulling rows. Each condition added a generator call, but a short query could leave the rest of the table unread. Combining `BETWEEN` with a color exclusion returned just `1`. A zero limit returned nothing.

### 092 · [`39e4991`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/39e4991e53ec0c6d997bb468043430dd80ddf026) · Open range and BM25 cursors in the VM

An index range produced rows alongside record IDs, while the text index produced IDs paired with scores. `SEEK_GE` discarded the range IDs and `BM25_SCORE` fetched each matching row and appended its score. Both paths could now reuse the projection loop, at the cost of a row fetch even for a score-only projection. With test doubles, the same loop returned an integer key and then a score of `0.75`.

### 093 · [`dba100f`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/dba100f250c19614157a6bbeb72293e30ea24554) · Join rows with index probes and nested loops

A join can find several partners for one key. The new `joined` generator kept every match, probing an integer index for each outer row and rescanning the inner table for other key types. Repeated scans could get expensive, but a hash table would have required space for the inner relation. The tests paired key `2` with both labels and eliminated one of two text matches using an inner filter.

### 094 · [`47c3c2e`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/47c3c2e5cc2f347714d4fc1db0605269b0e38cc4) · Bind SQL names and check predicate types

The VM read tuple positions, yet a query could name `id` on either side of a join. `Schema` laid out the left columns followed by the right columns and required each reference to identify one position. Searching the list during binding cost time on wide schemas but saved repeated name lookups during execution. The tests resolved `u.id` to position 2, rejected bare `id` and caught a numeric endpoint in a text range.

### 095 · [`1574fd2`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/1574fd27a759a6ff1b09be74389ef68afdcdf248) · Choose integer seek bounds and retain residual filters

The B+ tree accepted inclusive endpoints. For an integer key, the compiler could express `id > 5` exactly by starting at `6`. The new `access` rule chose the first usable range and left every other condition for the VM. This avoided estimating selectivity but could miss a narrower range later in the query. Tests kept `body = 'a'` as a filter and chose a scan for a fractional bound.

## Sorting with a finite memory budget

Related files · [`sort.py`](pydb_vm/vm/sort.py) · [`test_vm_sort.py`](tests/test_vm_sort.py)

**A bounded page cache cannot save a query that calls `sorted` on its entire input.** For a small ordered limit, retain up to K candidates. For a larger result, accumulate a batch, sort it, spill it and merge the runs. The two strategies have different limits. The cap of 16 refers to `vm.sort.ordered`. The text index uses its own top-K heap sized by the requested limit.

| Question | Small ordered limit | External sort |
| --- | --- | --- |
| What stays live? | Up to 16 winning rows for this VM sorter | A batch near 4 MiB of estimated tuple data, or a merge with up to eight input runs |
| When can the first result appear? | After examining all unsorted candidates | After building the runs and completing earlier merge passes |
| What could surprise us? | A single candidate can contain a very large body | A row can overshoot the threshold, JSON uses extra buffers, and scratch space can fill up |

For 65 runs, merging at most eight at a time gives 9 runs, then 2, then a final streamed merge. Doubling the fan-in can reduce passes, but increases the live input buffers and open-file count. The project tests eight as a working bound. Finding an optimal fan-in would require measurements across storage devices and row sizes.

### 096 · [`3ff7c36`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/3ff7c3692871c9b6bc3864d47d2594d40b65f767) · Merge sorted SQL runs with stable ties

Ordering more data than fits in memory starts with merging sorted pieces. Each temporary run stored one tuple per line as UTF-8 JSON, so an embedded newline stayed inside its field. JSON added encoding work but spared the sorter a second binary row layout. A descending `heapq.merge` preserved the original order of equal keys across two files and round-tripped Unicode and the largest signed 64-bit integer.

### 097 · [`a3a058b`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/a3a058b3da7239795b13eda254c668a3605c798a) · Cap external merge fan-in at eight files

Opening every run at once could exhaust the process’s file descriptors. `_passes` merged consecutive groups of up to eight inputs, deleted each completed group’s source files and reused the freed names for the next round. The extra reads and writes kept the number of open inputs bounded. A test began with 65 single-row files, forced two consolidation passes and matched Python’s stable sort in both directions.

### 098 · [`9b070e6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/9b070e67e51d054b8fb568db8cf28d2b38c82382) · Spill large sorts to temporary runs

The sorter could now build its own runs from a cursor it could read only once. `_external` added up the sizes of each tuple and its fields, spilling a sorted batch near 4 MiB. Small inputs stayed in memory, and a large final row could overshoot that estimate. Lowering the threshold to one byte forced 25 runs and confirmed cleanup after both early closure and full consumption.

### 099 · [`9cc43d6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/9cc43d66c3da1099e1ea9e6a66d25b4f131b300d) · Use bounded heaps for small ordered limits

A query asking for ten winners could skip writing sorted runs. For limits up to 16, `ordered` used `nsmallest` or `nlargest` to keep only the leading candidates. It still had to inspect the input because the last row might win. Tests compared both directions with slices of a stable sort, crossed the threshold at 17 and checked that stopping a disk merge early removed the temporary files.

### 100 · [`a8e6b3f`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/a8e6b3f2ac0d269f483c302a6ce31dee61b93d97) · Execute ordered limits in the bytecode loop

The VM gained `ORDER_BY`, which replaced the current cursor with the sorter’s iterator. Passing the limit into that instruction let the sorter choose a small heap or an external merge before `NEXT` asked for a row. This preserved the existing projection loop, although sorting could delay its first output. A hand-written program read `3, 1, 2` and emitted `3, 2` for a descending limit of two.

## Compiling a query without changing its answer

Related files · [`compiler.py`](pydb_vm/sql/compiler.py) · [`engine.py`](pydb_vm/sql/engine.py) · [`test_compiler.py`](tests/test_compiler.py) · [`test_engine.py`](tests/test_engine.py)

**Where is the optimizer?** The parsed `Select` object captures the logical request. `Schema` resolves positions and types. `access` and `compile_select` choose an input cursor and place predicates. `finish` emits ordering, projection and the loop. The design diagram separates these roles conceptually. In code, planning and instruction generation share a small compiler with no standalone cost model.

### The query that changes the winner

Add `EXPLAIN` before each query from the opening example. Here are the actual instructions from the completed engine, with the arguments laid out for comparison. `None` means that no upper limit is supplied to the scorer on the right.

```text
Unfiltered search                      With the extra condition ts > 150
0 BM25_SCORE 0 logs body outage 1        0 BM25_SCORE 0 logs body outage None
1 LIMIT 0 1                              1 EVAL_PRED 0 0 > 150 None
2 NEXT 0 1                               2 ORDER_BY 0 3 True 1
3 COLUMN 2 1 0                           3 NEXT 0 1
4 COLUMN 3 1 3                           4 COLUMN 2 1 0
5 YIELD_ROW 2 3                          5 COLUMN 3 1 3
6 JUMP 2                                 6 YIELD_ROW 2 3
                                         7 JUMP 3
```

1. In the left plan, the text index can keep one winner while it processes postings. The only heap row it needs to fetch is 140. `LIMIT` also bounds the output cursor.
2. In the right plan, the scorer must keep both candidates eligible. `EVAL_PRED` filters on column 0, the timestamp. Only 205 survives. `ORDER_BY` uses position 3, the score appended after the three stored fields, and retains one winner.
3. On the right, `NEXT 0 1` pulls from cursor register 0 into row register 1. That row is approximately `(205, 1.2, "outage resolved", 0.499176)`. The next two instructions copy positions 0 and 3 into registers 2 and 3.
4. `YIELD_ROW` emits those two registers. `JUMP 3` returns to the right-hand `NEXT`. Exhausting the cursor ends execution.

**The counterexample.** Pushing the right-hand limit into the scorer would keep 140 and discard 205. The filter would then discard 140. The caller would see zero rows even though 205 qualifies. This is a correctness constraint on optimization, independent of which plan is faster.

### 101 · [`cd1deb3`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/cd1deb311023839062aa264c58fda0319018af8d) · Compile projections and range queries to register bytecode

`compile_select` could finally turn a parsed single-table query into runnable instructions. It selected a scan or seek, added the remaining filters, then ordered or limited rows before projecting them. Keeping complete rows until projection allowed sorting by an unselected column, at the cost of carrying extra fields. Both plans returned `('y', 3)` for a test combining an integer bound, a text filter and descending order.

### 102 · [`bb9ef2e`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/bb9ef2e6deae6429ea8e572cd6b68dee44e02e81) · Push safe top K limits into ranked searches

An early `LIMIT 1` can hide the best qualifying document if the highest scorer fails a later filter. The compiler passed the limit to `BM25_SCORE` only when a single `MATCH` determined eligibility and descending score determined order. Other plans had to carry more candidates through the VM. In the regression test, adding `id = 2` discarded the leader and correctly returned the second hit with a score of `1.0`.

### 103 · [`1f8f12c`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/1f8f12c02925d69112e41e8ec1d395022bb94020) · Push filters into both sides of a join

Compiling joins made it possible to discard work on both sides. The compiler bound the equality keys to their tables, filtered outer rows before looking up partners and translated inner predicates to positions within the inner row. Keeping the written table order simplified binding but left join reordering for future work. With the keys reversed in `ON`, only key `2` triggered a probe, and the inner filter retained weight `1.5`.

### 104 · [`885decb`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/885decb37d003366f89b4de5bd7ac6b4b7f53ad0) · Execute SQL and explain the exact instruction stream

One generator, `execute`, now connected SQL text to storage. It ran `CREATE` and `INSERT` in transactions, opened the tables for a `SELECT` in one snapshot and let `EXPLAIN` yield the numbered instructions the VM would receive. Streaming kept results incremental, but callers had to iterate even to perform a write. A fresh database handle recovered timestamp `3` and ranked the row containing two occurrences of `test` first.

### 105 · [`50d49ab`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/50d49ab4018036104133228863e77762a741e0b1) · Verify EXPLAIN and cross-table SQL results

A correct answer alone couldn’t show whether the optimizer had used an index. New integration tests checked the opening opcode for a scan, a range and a ranked search, then checked instruction numbering and the final `JUMP`. Those assertions tied the tests to the current loop shape. Separate queries on stored tables preserved both owners at timestamp `2` and ranked Cal ahead of Ann after excluding Bob.

### 106 · [`ca8c9c1`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/ca8c9c1ec873be8efb2d76bc9fcdb442ef8b5228) · Allow a forced full scan for ranked comparisons

To compare the two search paths through the same SQL interface, the full-scan scorer moved into the engine behind `SCAN_SCORE`. It retokenized each document and wrote hit counts to a temporary file, trading file traffic for bounded working memory. Forced text scans supported only simple ranked limits. Before timing a 32-row query, the benchmark verified that both paths returned the same three timestamps and scores from four matches.

### 107 · [`8e6255a`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/8e6255a09df2e8777d74e9ad53d9d3c8bb01e3fa) · Expose SQL and checkpoint operations on the CLI

The `sql` command made it possible to pipe statements into the engine and read one JSON array per result row. Taking one statement per input line kept the interface easy to script and ruled out multiline statements on standard input. A subprocess test invoked `checkpoint` separately, then ran two queries that printed `[2]` and `["done"]`. Requesting a missing column produced an error and exit status 2.

## Making the memory claim testable

Related files · [`corpus.py`](bench/corpus.py) · [`acceptance.py`](bench/acceptance.py) · [`reference.py`](bench/reference.py) · [`test_corpus.py`](tests/test_corpus.py)

**What would count as evidence?** A generator can consume a 512 MiB stream while retaining only a tiny index. That alone would never make the page pool evict old data. This workload stores complete bodies, checkpoints, seeks each batch again, compares each regenerated body and measures frame occupancy. It asks the engine to recover stored data long after the input generator has moved on.

The comparison also needs an independent route to each answer. The SQL queries use the same parser and VM with the indexes enabled or disabled. The full-text scan derives term counts from heap bytes, while both plans share the tokenizer and score arithmetic. The hand-calculated checks from 067 and 072 protect against errors those paths could share.

### 108 · [`bcc890a`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/bcc890a40fb2b42b69abdf215a65a10257cf9a48) · Generate and verify synthetic log batches

Measuring search required documents with predictable matches and enough bytes to exercise overflow pages. `log_body` placed `outage` in every 32nd header, varied its frequency and repeated a digest-bearing status line to fill a fixed size. This made each body reproducible but gave the corpus unusually repetitive text. After checkpointing, a four-frame test forced eviction and verified all three 8 KiB bodies by seeking timestamps `31` to `33` in the index.

### 109 · [`ae1b4a6`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/ae1b4a66e0564887cb29dcf2a517a5e6f9c8958f) · Measure checkpointed corpus ingestion and memory

The next question was how memory changed as the corpus grew. `populate` sampled Linux `VmRSS` at batch boundaries roughly 64 MiB apart, recorded the process high-water mark `VmHWM` and counted hits, misses and evictions separately. Its timer included checkpointing and verification, so the result covered more than insertion. Five records in batches of two filled an eight-frame pool, preserved the final record and produced the expected top hit.

### 110 · [`5caf101`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/5caf10113bb207a7526eda00fe8c3fbb839f74f5) · Check selective SQL against forced scans

The benchmark now asked the engine for timestamps `27` and `28` and the ten best `outage` hits. Each query opened a fresh database handle so an earlier plan could leave no frames in the next plan’s pool. Linux could still serve cached file pages. On 34 documents, `EXPLAIN` distinguished all four access paths, and both search plans returned the same scores with timestamp `32` ahead of `0`.

### 111 · [`f9b04f7`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/f9b04f7d930bb2c4e9c048e6d70c8ea9167c64c9) · Measure forced and indexed queries with new pools

Running the scan first every time could favor the index by warming file pages. `compare` alternated the order and rejected changes in timestamps, ordering or scores. It also timed two shortcuts, reading the whole file in 1 MiB blocks and fetching known winners directly. These gave optimistic references because they skipped decoding or discovery. A five-document test requested two rounds and verified that both direct-fetch timings were recorded.

### 112 · [`074c2ae`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/074c2ae14654bdbb8254cd19301468d6559491c4) · Package corpus and recovery checks in one command

One executable, `./bench.sh`, now ran corpus creation, query comparisons and the 10,000-attempt recovery check in sequence. The driver required at least 500 million body bytes, a pool that filled all 8,192 frames and evidence of eviction. It divided median scan time by median indexed time to reduce sensitivity to a single slow trial. A small test verified a fivefold speedup from two deliberately uneven sets of timings.

## Failures discovered between layers

Related files · [`database.py`](pydb_vm/database.py) · [`__main__.py`](pydb_vm/__main__.py) · [`ingest_perf.py`](bench/ingest_perf.py) · [`wal_crash_check.py`](bench/wal_crash_check.py)

**Why return to locking after building SQL?** A component can pass all its local tests and still break when another layer reuses bytes or bypasses a contract. Four late fixes involved interactions between components. The final measurement changes also repaired weaknesses in what a passing test could tell us.

| Earlier assumption | Counterexample | Fix to inspect |
| --- | --- | --- |
| Saving a WAL length freezes the prefix | Tail repair can truncate and reuse bytes while the reader builds its map | 113 keeps the lock through map construction |
| A checkpointed file can always stand alone | A missing anchor can make stamped rows invisible | 114 checks the first page against the recovered LSN |
| A valid raw append is safe on any page file | A new row could bypass every SQL index | 115 guards the old writer |
| The printed plan describes what the VM does | The join helper could still probe an index when a scan was requested | 116 makes dispatch honor the plan |

The WAL remains part of the durable database. Stop writers, close readers and copy the main file and its matching `.wal` together while idle. Use a single canonical path so processes agree on the companion files. `.writer` coordinates access. It contains no row data.

### 113 · [`78ba56b`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/78ba56be7828d8bd56f665071b0de10e25fa74a9) · Protect prefix selection against concurrent WAL repair

A reader could measure the log length, release its lock and start validating bytes just as a writer truncated an incomplete tail. Snapshot construction now held a shared WAL lock through validation, and writer startup took an exclusive lock for repair. This could delay a writer while a reader built its page map. A second descriptor confirmed both conflicts and acquired the exclusive lock once the snapshot was ready to use.

### 114 · [`40378c1`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/40378c1c73986bbc988f22a0d00f0951ae3acdd8) · Reject a missing WAL for a stamped database

After a checkpoint, the remaining WAL marker still carried the sequence number needed to interpret row visibility. Losing it could make committed versions appear too new. `_view` compared the stamp on page zero with the snapshot’s log sequence number. That inexpensive check caught a missing anchor without scanning every page, though it could miss a stale log whose sequence still exceeded that stamp. Removing the WAL after checkpointing caused both reads and writes to fail.

### 115 · [`9696d91`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/9696d912bbea5aa058ecaf6431204698384b83c2) · Block unlogged raw inserts into typed databases

The raw `insert` command could append a slot to a SQL data page without updating its indexes. Under the file’s writer lock, the CLI now refused raw writes whenever a companion WAL existed or page zero carried a sequence stamp. This conservative rule also disqualified an otherwise raw heap beside an empty WAL. Before and after checkpointing, the test verified exit status 2, unchanged database bytes and the same indexed result.

### 116 · [`ef3289d`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/ef3289d77e36bab015ddb2f6eaeffdceea0c769c) · Honor scan hints on joins and disambiguate score columns

A forced scan could still probe the inner integer index because the VM chose its join by key type. The compiler now emitted `NESTED_LOOP` when indexes were disabled, and the VM honored it. Tests matched both join results. They also exposed a naming tradeoff under `MATCH`. Unqualified `score` now selected the computed rank, so the query used `scores.score` to retrieve the stored integer `77` alongside the floating-point score.

### 117 · [`e566006`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/e566006d279d76469e1d3154be5144b2bae9885b) · Compare indexed ingestion with a synced flat file

How much time would it take just to generate, persist and verify the same log bodies? A flat-file comparison wrote each body at a known offset, called `fsync` once per batch and checked every read against the generator. It skipped logging, indexing and checkpoints, making it an optimistic reference for the database. Each of three paired trials used 512 MiB per method, and a three-record test exercised a short final batch on both paths.

### 118 · [`b53bfac`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/b53bfac3d7d91f592fbfa68cd0db83493d5cdd6c) · Report recovery outcomes and reject wrong payloads under optimization

Python can remove `assert` statements under `-O`, which could let the crash harness report success without checking recovered contents. Explicit `RuntimeError` branches cost a payload comparison for every committed page and kept verification active in optimized runs. The report also separated acknowledged commits, transactions synced before the child died and interrupted pairs that stayed absent. This made the distinction between acknowledgment and durability visible. Substituting the wrong recovered payload now failed a one-transaction test.

### 119 · [`d154c22`](https://github.com/weeneat/Ouf-Of-Core-SQL-Search-Engine-With-a-ByteCodeVM/commit/d154c22590795ba1b99bc40584243dd67f2a9151) · Publish architecture and full-scale acceptance evidence

The architecture diagram and report separated the 32 MiB page budget from peak process memory of 78,644 KiB. On 512 MiB of repetitive synthetic logs, ratios of median query times reached 251.7× for two timestamps and 751.1× for BM25 top ten. Three trials per plan supported a median, leaving tail latency unmeasured. A regression test ran the documented example after `checkpoint`, returned timestamp `140` for the best match and confirmed that `EXPLAIN` began with `SEEK_GE`.

## What the measurements establish

The [acceptance report](BENCHMARKS.md#acceptance-results) records the Linux run at `ef3289d`. The full database occupied 541,491,200 bytes. Its 512 synthetic ASCII bodies each occupied 1 MiB. Each query started with a fresh engine pool. The Linux page cache could retain file contents. One foreground thread ran on an Intel Core i7-10750H with CPython 3.14.4 and ext4 on NVMe.

| Workload | Full scan median | Index median | Ratio of medians | Verification |
| --- | ---: | ---: | ---: | --- |
| Two timestamps, 27 and 28 | 1,667.63 ms | 6.63 ms | 251.7× | Same two ordered timestamps |
| Ten highest scores for `outage` | 21,122.93 ms | 28.12 ms | 751.1× | Same ten timestamps, scores and order |

The indexed range took 6.09–12.99 ms across three runs. The indexed text query took 27.43–30.71 ms. The fastest measured shortcuts fetched preselected winners in 5.63 and 25.72 ms. Taking the fastest complete run as a provisional practical target puts median throughput at 91.9% and 97.5% of practical, respectively. Practical throughput reached 92.5% and 93.8% of those optimistic proxies. Three observations give only a rough comparison. They say little about tail latency.

**Where the speedup comes from.** A forced range scan reconstructs large bodies even though the result contains only timestamps. A forced text scan tokenizes the corpus again. Only 16 of the 512 documents contain `outage`. Either kind of scan has much more work than fetching a few rows. Smaller rows, frequent matches, different vocabulary or a scan that could skip unselected fields could materially reduce these ratios. The results compare two paths inside this engine. There was no comparison with another database product.

**The cost of ingestion.** In three trials the median time to generate, insert, checkpoint and verify the corpus was 30.82 seconds. That works out to 16.61 MiB/s of verified body data. The synced flat-file proxy took 0.77 seconds at the median. The proxy knows every address and omits index maintenance, logging and database checks. The gap measures their combined cost with the rest of the engine. It cannot isolate any one bottleneck.

**Three different memory questions.** The pool reached its 8,192-frame ceiling and evicted 124,824 pages. Of the ingestion workload’s successful requests, 14.31% hit resident frames. After the first 64 MiB, the spread of sampled process RSS was 724 KiB. Peak RSS was 64.2 MiB during ingestion and 76.8 MiB across ingestion and queries. The 32 MiB figure counts resident frame payloads per database handle. Temporary buffers, decoded rows, Python objects, private indexes and the OS page cache have different lifetimes and accounting.

**Recovery arithmetic.** Of 10,000 attempts, 9,897 returned success. Of 103 killed writers, 38 had already synced and 65 had incomplete groups. Recovery therefore had to find `9897 + 38 = 9935` complete pairs and zero leaked pages from the other 65. It did. The workload exercises randomized payloads on fresh two-page groups with chosen interruption points. Power failure, repeated overwrites of the same hot pages and arbitrary filesystem damage remain outside that evidence.

## Why these alternatives have different costs

The following alternatives are a retrospective design review. The last column gives a reason to revisit each decision.

| Choice in this build | Plausible alternative | What would change the decision? |
| --- | --- | --- |
| One writer and snapshots over a committed WAL prefix | Multiple concurrent writers with conflict detection | If time waiting for the writer lock dominates, first measure shorter transactions and batching. Parallel writers also need coordinated allocation, validation and abort handling. |
| Disk-backed map built for every view | A shared version index maintained across commits | Repeated snapshot creation over a long WAL may dominate short queries. Sharing the map requires a safe publication boundary and a way to retire old versions. |
| Automatic indexes for integer and text fields | Explicit user-selected indexes or bulk construction | For append-heavy workloads, unused indexes can consume more I/O than they save. A bulk builder must publish its tree and matching catalog atomically. |
| Mutable B+ trees for postings and lengths | Immutable compressed posting segments | Segments can favor sequential writes and reduce storage. They introduce merge scheduling, multiple search streams and a new recovery protocol. |
| Integer index probes and nested scans in written join order | Hash join with disk partitioning | Large unindexed joins can repeatedly scan the inner table. A hash join needs memory accounting, handling for skewed keys and a spill policy. |
| Inspectable register instructions | Direct interpretation or vectorized batches | Direct execution may win on very short queries. Batches may reduce Python dispatch on long scans, but need cancellation, memory and partial-batch semantics. Measure time per emitted row separately from page reads. |

## What to look for when something goes wrong

| Symptom | First observation to collect | How to interpret it |
| --- | --- | --- |
| A scan and an indexed query disagree | Run both on one **unchanged** fixture with a deterministic order. Compare RIDs, then row bytes, then scores. | Missing IDs suggest an index or visibility problem. Matching IDs with wrong fields point toward decoding or column binding. |
| A ranked query loses its only qualifying hit | Inspect the limit operand of `BM25_SCORE` and the positions of `EVAL_PRED` and `ORDER_BY`. | A finite scorer limit before a residual predicate can discard the best eligible document. Replay the two queries at the start. |
| A checkpoint waits indefinitely | Look for a partially consumed `execute` generator in the same process, then check other readers. | A running SELECT generator owns a snapshot. Exhaust it or close it before requesting an exclusive checkpoint. Opening a second handle will not release the first lock. |
| A one-row query slows down after many inserts | Measure WAL bytes, snapshot construction time and time to first row before and after an idle checkpoint. | A fast B+ tree descent still follows a potentially expensive scan of the committed log. |
| The pool stays at 8,192 frames but process memory increases | Separate per-handle pool counts, current RSS, high-water RSS, largest record, distinct terms and sort sizes. | `row_at` joins overflow chunks into a full record. The tokenizer’s counter and the sorter may retain more data outside the pool. A historical high-water mark cannot fall. |
| Disk usage keeps rising after deletion | Inspect free lists, tombstoned slots, WAL length and temporary run files separately. | Recycling a page makes it available for reuse inside a structure. It does not truncate the database file. |
| Reopening reports a missing or stale WAL | Preserve the main file and its matching log together. Check the backup boundary before attempting recovery. | A 20-byte log can be the only surviving anchor. The page-zero guard is a partial consistency check. Creating an empty log can hide evidence. |

## What to build next

The priorities below are proposals. Each starts with a falsifiable test so that an improvement can be demonstrated or rejected.

1. **Protect file identity and uncertain commits.** Give the database and WAL a shared persistent identifier and generation. Test swapping two logs with plausible LSNs, truncating an anchor and retrying a request after the client loses its acknowledgment. Require an explicit mismatch error and define retry semantics before offering automatic retries. A unique request ID would need to commit atomically with its effects.
2. **Expand recovery and concurrency tests.** Repeatedly overwrite a small set of rows while a separate reader holds a snapshot. Interrupt a writer during a page transfer, a multi-page split, a commit sync and a checkpoint. Verify both indexes against a reference history after reopening. Add injected short transfers, I/O failures and low-disk-space cases. Use a separate controlled setup for power-loss testing.
3. **Find the true cost of reading a little data.** Vary the number of commits since checkpoint while holding the table and query result fixed. Record snapshot-open time, first-row latency, pages read, bytes decoded and time stalled behind locks. If full bodies dominate a timestamp-only query, prototype an index-only path with a visibility check. A fast stale answer fails the experiment.
4. **Test a less favorable workload.** Hold total bytes fixed and compare many short log messages with the original large repetitive documents. Sweep match frequency, timestamp selectivity, vocabulary size, joins and concurrent readers. Report matched results and repeated distributions. Collect enough independent observations before reporting p95 or p99, and identify which caches were warm.
5. **Make planning responsive to data.** Compare the current first-eligible-range rule with estimates based on table size, key distribution and posting counts. Measure a common term and a rare term separately. Persisting document frequency could eliminate a postings pass, but every successful insert and rollback must leave the frequency correct.
6. **Complete mutation semantics before broadening SQL.** The heap and B+ tree can delete records. SQL has no UPDATE or DELETE. A safe implementation must update the heap, integer indexes, postings, document lengths and collection totals atomically. Test an old reader, a new reader and a crash between every pair of updates. Add reclamation only after establishing which snapshots can still see each version.

### A way to study the implementation

Start by predicting a result. Use the command in the middle column to check it, then explain the observation in the last column. Run from the repository root.

| Question | Check | What a good explanation includes |
| --- | --- | --- |
| Why does an empty record consume space? | `python3 -m unittest discover -s tests -p test_page.py -v` | A slot has an identity even when its payload interval is empty. |
| Why can a writer commit while a reader remains open? | `python3 -m unittest discover -s tests -p test_snapshot.py -v` | Distinct locks protect snapshot lifetime, WAL publication and writer serialization. |
| Why must a split repair the next leaf? | `python3 -m unittest discover -s tests -p test_btree.py -v` | Point routing and leaf traversal have separate invariants. |
| How can two correct-looking plans yield different ranked rows? | `python3 -m unittest discover -s tests -p test_compiler.py -v` | A filter can change which documents qualify for top K. |
| Which checks run across all layers? | `python3 -m unittest discover -s tests -v` | The accepted implementation ran 125 tests. Unit tests, integration tests and the full workload answer different questions. |

For the full experiment, use `./bench.sh` in a disk-backed checkout with at least 1 GiB free. It creates temporary databases, retokenizes the full corpus for scan comparisons and kills its own test children. `python3 -m bench.ingest_perf` repeats the separate flat-file comparison. The [benchmark ledger](BENCHMARKS.md) provides fixtures and measurements for individual changes. The [design](DESIGN.md) and [progress ledger](PROGRESS.md) retain the acceptance criteria and résumé evidence.

**One question worth keeping.** Suppose a change makes the timestamp query ten times faster by returning keys straight from a leaf. Which tests would convince you that a rolled-back row, a deleted row and a row visible only to an older snapshot can never appear in the wrong result? That is where the storage layout, recovery rules and optimizer meet.

## Publication note

### 120 · Document the implementation in Git order

This documentation commit adds the guide and checks its chronology against all 119 preceding revisions. The [new benchmark](BENCHMARKS.md#120--document-the-implementation-in-git-order) times the opening example’s filtered top-one query. It clarifies the evidence for two older milestones. Commit 030 checked a successful commit sync and a later page-ID error. Short writes were exercised in 029 and the failed database sync in 032. Commit 049 filled the first page exactly **after** allocating a second one. The historical timings and implementation are unchanged. To identify this publication without embedding a circular hash, run `git log --diff-filter=A --format="%h %s" -- IMPLEMENTATION.md`.

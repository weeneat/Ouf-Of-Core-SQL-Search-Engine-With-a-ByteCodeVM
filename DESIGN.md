# Out-of-core SQL and full-text search engine

Build a Linux command-line database in Python 3.10+ using the standard library. Load local manuals or logs into one main database file, close it, reopen it, and query a corpus larger than the page cache. A companion write-ahead log (WAL) supports recovery.

For example, given a logs table, `SELECT message FROM logs WHERE ts BETWEEN 100 AND 200` should find rows through a timestamp index. A text query using `MATCH` should return the ten highest-scoring documents when requested. `EXPLAIN` should show which instructions each query runs.

## How a query will run

SQL text → parser → logical plan → optimizer → bytecode → register VM → rows. The optimizer pushes filters toward scans and selects a table scan, B+ tree cursor, or text index. Cursor reads go through the buffer pool and pager. All persistent indexes use pages.

## Build sequence and acceptance checks

| Stage | What to build | Evidence to collect |
| --- | --- | --- |
| 1. Store rows | Use 4,096-byte slotted pages, exact positional I/O, free-space tracking and overflow chains for long text. Add a pinned buffer pool and insert/scan CLI. | Insert variable-length records, close the file and scan identical records after reopening. Force eviction with a tiny pool. |
| 2. Recover writes | Give page changes log sequence numbers. Checksum WAL records with CRC32, sync committed changes before acknowledgment, and checkpoint safely. | Kill a writer during append, commit and checkpoint. Reopen and check committed rows and transaction atomicity. |
| 3. Index keys | Store B+ tree routing nodes and linked leaves on disk. Split full nodes and merge underfilled nodes on deletion. | Force splits and merges with tiny nodes. Compare point and range results with a reference scan. |
| 4. Rank text | Tokenize documents, store postings and document lengths, and score matches with BM25. Keep the best K hits in a bounded heap. | Compare disk-backed rankings with hand-scored examples, including repeated terms and ties. |
| 5. Execute SQL | Support CREATE TABLE, INSERT and SELECT over integer, float and text columns, with predicates, MATCH, ordering, limits and simple two-table joins. Compile to a register VM. | Check query results and inspect EXPLAIN for a scan, an indexed range and a ranked search. |
| 6. Isolate and measure | Track row versions for snapshot readers and serialize writers with Linux file locks. Package a repeatable benchmark and architecture diagram. | Hold a reader snapshot across a writer commit. Ingest 500 MB or more, compare scan/index latencies, and exercise recovery across 10,000 transactions with injected kills. |

## Storage and measurement decisions

The first data-page header uses little-endian unsigned fields. Bytes 0–3 identify the page, 4–11 hold its log sequence number, 12–13 hold the start of record data, and 14–15 count slots. Slots grow forward from byte 16 and records backward from offset 4096. A new page has 4,080 free bytes.

Each slot reserves two bytes for a record offset and two for its length. A header fits when `16 + 4 × slot_count ≤ record_start ≤ 4096`. Equality on the left means the directory meets the record area with zero free bytes. Header validation checks these boundaries before any slot or record is read.

Inserting one record returns its zero-based slot number. The first record on an empty page can hold up to 4,076 payload bytes. A zero-length payload is valid and consumes only its four-byte slot. A failed capacity check preserves the entire page.

The production pool will hold at most 8,192 frames (32 MiB of page bytes). Pin counts protect pages in use. LRU-K eviction will choose among unpinned frames. The durable WAL must cover a dirty page before it reaches the database file. Track peak resident memory separately because Python objects and query state consume additional space.

## Work cadence

Budget 9 hours every day, 63 hours per week. A sample day gives 2 hours to reading and examples, 3 to one small change, 2 to tests and failure cases, 1 to explaining the code and 1 to review and evidence. Each stage spans multiple commits. Advance when its checks pass.

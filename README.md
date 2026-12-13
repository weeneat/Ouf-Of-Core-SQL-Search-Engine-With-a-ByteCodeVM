# Out-of-core SQL and BM25 search in Python

Query a local database with a small SQL compiler and register virtual machine. Integer filters can seek into a disk B+ tree. `MATCH` ranks text with BM25. Run it on Linux with Python 3.10 or later and the standard library.

| Query on 512 MiB of synthetic logs | Full scan | Indexed | Speedup |
| --- | ---: | ---: | ---: |
| Two timestamps out of 512 | 1,667.63 ms | 6.63 ms | 251.7× |
| BM25 top 10 for `outage` | 21,122.93 ms | 28.12 ms | 751.1× |

Medians from three queries per plan on an Intel Core i7-10750H with CPython 3.14.4 and NVMe storage. Every query started with an empty engine cache. Linux could cache file pages. These synthetic logs have unusually large rows and repeated text. The speedups depend heavily on selectivity, row size and the cost of retokenizing the corpus. [Recorded trials and plans](BENCHMARKS.md#acceptance-results)

[Read the implementation guide](IMPLEMENTATION.md) to follow one row from its page bytes to its BM25 score, explore the commit history and review design tradeoffs and open problems.

## Try it on a fresh database

Run these commands from the repository root. The CLI accepts one statement per input line or a single quoted argument. Each result is a JSON array.

```sh
dir=$(mktemp -d)
db="$dir/events.db"
python3 -m pydb_vm sql "$db" <<'SQL'
CREATE TABLE logs (ts INT, cost FLOAT, body TEXT)
INSERT INTO logs VALUES (101, 0.1, 'mirror online')
INSERT INTO logs VALUES (140, 2.3, 'mirror outage outage')
INSERT INTO logs VALUES (205, 1.2, 'outage resolved')
SQL
python3 -m pydb_vm checkpoint "$db"
python3 -m pydb_vm sql "$db" "SELECT ts,body FROM logs WHERE ts BETWEEN 100 AND 200 ORDER BY ts"
python3 -m pydb_vm sql "$db" "SELECT ts FROM logs WHERE MATCH(body,'outage') ORDER BY score DESC LIMIT 1"
python3 -m pydb_vm sql "$db" "EXPLAIN SELECT ts FROM logs WHERE ts BETWEEN 100 AND 200"
```

The range returns `[101, "mirror online"]` and `[140, "mirror outage outage"]`. The top hit is `[140]`. The first EXPLAIN row is `[0, "SEEK_GE", 0, "logs", "ts", 100, 200]`. The first zero is the instruction address and the second is the cursor register.

For a join, use the same database.

```sh
python3 -m pydb_vm sql "$db" <<'SQL'
CREATE TABLE alerts (ts INT, owner TEXT)
INSERT INTO alerts VALUES (140, 'ops')
SELECT logs.ts,owner FROM logs JOIN alerts ON logs.ts=alerts.ts WHERE cost>1
SQL
```

This returns `[140, "ops"]`. The engine filters the left stream before probing the right integer index. Text and float joins use nested scans.

## Architecture

```mermaid
flowchart TB
    SQL[SQL text] --> Parser[Lexer and recursive descent parser]
    Parser --> Plan[Bind columns, push filters down, choose indexes]
    Plan --> Code[Register bytecode]
    Code --> Explain[EXPLAIN]
    Code --> VM[Row cursors and register VM]
    Parser --> Writes[CREATE and INSERT]
    VM --> Heap[Versioned heap and overflow chains]
    VM --> Tree[B+ tree range scans]
    VM --> Rank[BM25 and bounded top K]
    Rank --> Tree
    Rank --> Heap
    Tree --> Snap[Snapshot of committed pages]
    Heap --> Snap
    Snap --> Pool[8192 frame LRU-2 pool]
    Pool --> Data[Database pages]
    Pool --> WAL[Checksummed WAL]
    Writes --> Stage[Private staged pages and index updates]
    Stage -->|commit and fsync| WAL
    WAL -->|exclusive checkpoint| Data
```

- **Reads** use a fixed committed log prefix. A temporary on-disk map locates the latest page in that prefix. The shared pool holds up to 32 MiB of 4 KiB frame data per database handle. Python objects, row copies, sorting, temporary files and the Linux page cache have separate costs.
- **Writes** use one writer lock, private staging files and a CRC32 log. The writer syncs the commit marker before returning success. A checkpoint waits for open snapshots, replays verified images, syncs the data, then replaces the log with a synced sequence-number anchor.
- **Keep the files together.** Use one canonical path. Copy the main file and its `.wal` together while idle, even after checkpointing. The `.writer` file coordinates writers. Keep the directory writable for scratch files. Close or exhaust Python query iterators before checkpointing. Run checkpoints between bulk batches to bound log size and snapshot startup work.

## SQL scope

- Tables use signed 64-bit integers, finite doubles and UTF-8 text. Each integer and text column gets its own index. Use single quotes with doubled quotes for escapes.
- Project names or `*`, optionally join a second table on equal keys of the same type, combine comparisons and inclusive `BETWEEN` with `AND`, and order by one column with an optional nonnegative `LIMIT`. Qualify ambiguous names. Without ordering, access paths can return different row orders.
- One `MATCH(column, 'terms')` can target a text column of the first table. Matching any term qualifies. The default is descending score. Under MATCH, `score` means the ranking and `logs.score` addresses a stored field. Ties in the simple ranked search favor smaller record IDs. Additional predicates and joins run before the final limit.
- SQL covers CREATE TABLE, INSERT INTO ... VALUES, SELECT and EXPLAIN SELECT. Aliases, NULLs, aggregates, OR, UPDATE and DELETE are outside this subset. Heap and tree deletion are available in the lower-level APIs. In Python, consume `pydb_vm.sql.engine.execute(db, sql)` even for writes, since it returns a generator.

## Reproduce the checks

```sh
python3 -m unittest discover -s tests -v
./bench.sh
python3 -m bench.ingest_perf
```

Use a disk-backed checkout with at least 1 GiB free. The benchmark creates temporary databases under the repository root and sends SIGKILL only to its own test children. It checks 512 MiB of synthetic text, compares indexed and scanned SQL results, and verifies 10,000 two-page WAL transactions. The last command separately times three matched ingestion trials. See [full measurements and limitations](BENCHMARKS.md#acceptance-results), [design](DESIGN.md) and [implementation and résumé evidence](PROGRESS.md).

## Other storage examples

Keep the raw heap, standalone text index and SQL examples in separate files. The low-level heap CLI has no transaction log. To index text from real local files without creating a SQL schema, stream JSON pairs into a standalone text index.

```sh
root=$(python3 -m pydb_vm.text_cli create "$dir/docs.db")
python3 -c 'import json, pathlib; print(json.dumps([1, pathlib.Path("README.md").read_text()]))' |
    python3 -m pydb_vm.text_cli ingest "$dir/docs.db" "$root"
python3 -m pydb_vm.text_cli query "$dir/docs.db" "$root" "checkpoint" --limit 10
```


### Try a page

Use Python 3.10 or newer. The project uses the standard library. Run this example from the repository root.

```sh
python3 - <<'PY'
from pydb_vm.io_layer.page import empty_page, insert_record, read_page_header, read_record

page = empty_page(513)
slot = insert_record(page, b"cat")
print(slot)
print(read_record(page, slot))
print(read_page_header(page))
PY
```

Expected output

```text
0
b'cat'
PageHeader(page_id=513, lsn=0, record_start=4093, slot_count=1)
```

The three bytes of `cat` occupy offsets 4093 through 4095. Slot 0 lives at offsets 16 through 19 and stores the record's starting offset and length. A second insert appends another slot and places its payload immediately before `cat`.

### Page layout

| Region | Contents |
| --- | --- |
| First 16 bytes | Little-endian page ID, log sequence number, start of record data, and slot count |
| Slot directory | Four bytes per record, growing forward from offset 16 |
| Free space | Bytes between the end of the directory and the start of record data |
| Record data | Variable-length payloads, growing backward from the end of the page |

An empty page fits one payload of up to 4,076 bytes. Every insert checks that both the payload and its slot fit before writing. A zero-length payload uses one slot.

### Insert and scan a raw heap

The CLI accepts one hexadecimal record per line. An empty line stores an empty record. From the repository root with a fresh database, these commands append two records to a file and read them back in another process.

```sh
printf '636174\n00ff0a\n' | python3 -m pydb_vm insert records.db
python3 -m pydb_vm scan records.db
```

The scan prints `636174` and `00ff0a` on separate lines. Repeat inserts append records to the file.

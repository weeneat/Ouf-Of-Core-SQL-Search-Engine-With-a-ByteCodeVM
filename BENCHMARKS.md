# Per-commit performance evidence

Each numbered entry belongs to the commit that introduced it. Times are medians of trial averages. Parentheses show their minimum and maximum. In the numbered microbenchmarks the first throughput percentage is practical divided by ideal, the second is current divided by practical. Results above 100% mean the current code beat the chosen practical comparison.

## Acceptance results

Run `./bench.sh` from the root. The integrated engine at `ef3289d` passed the full run on Linux 7.0.0-48-generic, ext4 on NVMe. The subsequent benchmark-only changes add a flat-file comparison and explicit recovery outcome counts. Use `python3 -m bench.ingest_perf` at `e566006` or later to repeat the independent three-trial ingestion comparison. The engine uses one foreground thread. Kill checks fork short-lived children.

| Query on 512 MiB of synthetic logs | Full scan | Indexed | Speedup |
| --- | ---: | ---: | ---: |
| Two timestamps out of 512 | 1,667.63 ms | 6.63 ms | 251.7× |
| BM25 top 10 for `outage` | 21,122.93 ms | 28.12 ms | 751.1× |

Medians from three queries per plan on an Intel Core i7-10750H with CPython 3.14.4 and NVMe storage. Every query started with an empty engine cache. Linux could cache file pages. These synthetic logs have unusually large rows and repeated text. The speedups depend heavily on selectivity, row size and the cost of retokenizing the corpus.

### What each trial did

The generator created 512 ASCII log bodies of 1,048,576 bytes each. Each repeats a status line with a digest derived from its header. One in 32 documents contains the term `outage`, repeated one to four times. The SQL table has a timestamp index and a full-text index. The driver commits 16 documents per batch through the WAL, checkpoints, opens a new snapshot, seeks the batch’s timestamp range and verifies every stored byte against the generator. The database occupied 541,491,200 bytes.

The integrated run took 31.41 s for creation, insertion, indexing, sync, checkpoint and verification. It recorded 22,207 hits, 133,016 misses (14.31% hits), 124,824 evictions and a peak of 8,192 resident frames. Frame payloads occupied at most 32 MiB. Process RSS peaked at 65,768 KiB during ingestion and 78,644 KiB across ingestion and queries. The process reads and writes through the Linux page cache, which is outside the frame budget.

| Input MiB verified | Process RSS KiB |
| ---: | ---: |
| 0 | 20872 |
| 64 | 60660 |
| 128 | 61376 |
| 192 | 61376 |
| 256 | 61364 |
| 320 | 61368 |
| 384 | 60796 |
| 448 | 61372 |
| 512 | 61384 |

After the first 64 MiB, sampled RSS stayed within 724 KiB. The 512 MiB corpus is 16 times the page pool. The test establishes a bounded engine cache on this workload. It does not simulate 32 MiB of physical system RAM.

### Matched performance comparisons

All times below are milliseconds per complete operation. Each row reports the median and min–max of three measurements. The separate ingestion trial alternates the engine and the flat-file proxy. For each query the first and third pairs run the scan first. The second pair runs the index first. SQL timing includes snapshot opening, parsing, planning, VM execution, fetching and materializing output. It excludes CLI startup, EXPLAIN and validation. The process never drops the kernel cache.

| Operation | Current ms (range) | Practical ms | Ideal proxy ms | Current / practical rate | Practical / ideal rate | Current / ideal rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ingest and verify | 30,819.37 (30,468.10–32,769.48) | 30,468.10 | 752.14 | 98.9% | 2.5% | 2.4% |
| Range scan | 1,667.63 (1,660.18–1,742.66) | 1,660.18 | 67.16 | 99.6% | 4.0% | 4.0% |
| Range index | 6.63 (6.09–12.99) | 6.09 | 5.63 | 91.9% | 92.5% | 84.9% |
| BM25 scan | 21,122.93 (20,085.68–22,695.23) | 20,085.68 | 62.47 | 95.1% | 0.3% | 0.3% |
| BM25 index | 28.12 (27.43–30.71) | 27.43 | 25.72 | 97.5% | 93.8% | 91.5% |

For these three-trial macrobenchmarks the practical estimate is the fastest observed full implementation, with identical checks. The ideal proxy uses the fastest measured shortcut. Both are optimistic and sensitive to scheduling and cache state. The percentages use inverse times. A 90% ratio means a 10% throughput gap. No absolute physical limit or tail-latency estimate follows from three samples.

- The ingestion proxy uses raw generated bodies at known offsets with one file sync per batch and exact readback. It skips the table, log, checkpoints, indexes and memory accounting. Its three trials took 773.63 (752.14–1,208.67) ms. The database trials took 30.819, 32.769, 30.468 s in run order, yielding 16.61 MiB/s at the median.
- The scan proxy sequentially reads the complete database in 1 MiB blocks without decoding, filtering or scoring. Its range and text trial medians (ranges) were 71.16 (67.16–71.26) and 62.71 (62.47–66.18) ms.
- The indexed proxy opens a new snapshot and fetches the winning rows given their record IDs, bypassing index traversal, ranking and the VM. Its range and text trial medians (ranges) were 6.40 (5.63–7.31) and 25.88 (25.72–27.35) ms. The proxy and engine both reconstruct full rows even for narrow projections.

### SQL and plans

```sql
SELECT ts FROM logs WHERE ts BETWEEN 27 AND 28 ORDER BY ts
SELECT ts, score FROM logs WHERE MATCH(body, 'outage') ORDER BY score DESC LIMIT 10
```

The forced scan and indexed plans returned identical rows and scores each time. Range timestamps were 27 and 28. The ranked timestamps were 96, 224, 352, 480, 64, 192, 320, 448, 32, 160. BM25 scan time includes a full tokenization pass and spooling term counts for matching rows. The indexed path scores only posting hits and fetches ten winning rows. The following plans show the forced scan first in each pair. Each line begins with the instruction address.

**Timestamp range**

~~~text
0 OPEN_CURSOR 0 logs
1 EVAL_PRED 0 0 between 27 28
2 ORDER_BY 0 0 False None
3 NEXT 0 1
4 COLUMN 2 1 0
5 YIELD_ROW 2
6 JUMP 3
~~~

~~~text
0 SEEK_GE 0 logs ts 27 28
1 ORDER_BY 0 0 False None
2 NEXT 0 1
3 COLUMN 2 1 0
4 YIELD_ROW 2
5 JUMP 2
~~~

**Ranked text**

~~~text
0 SCAN_SCORE 0 logs body outage 10
1 LIMIT 0 10
2 NEXT 0 1
3 COLUMN 2 1 0
4 COLUMN 3 1 2
5 YIELD_ROW 2 3
6 JUMP 2
~~~

~~~text
0 BM25_SCORE 0 logs body outage 10
1 LIMIT 0 10
2 NEXT 0 1
3 COLUMN 2 1 0
4 COLUMN 3 1 2
5 YIELD_ROW 2 3
6 JUMP 2
~~~

### Crash verification

The same run executed `python3 -m bench.wal_crash_check .` with seed 513. Each attempt used two pages containing the same random 16-byte payload. The driver selected 103 children for SIGKILL at an image boundary, after seven bytes of a commit marker, or after sync. It reopened the writer after each kill and checked every page after final recovery.

| Outcome | Transactions |
| --- | ---: |
| Acknowledged and recovered | 9,897 of 9,897 |
| Synced before death and recovered | 38 of 38 |
| Interrupted before a complete marker and absent | 65 of 65 |
| Partial pairs or lost acknowledgments | 0 |

Repeating the 10,000-attempt test at `b53bfac` with `python3 -O -m bench.wal_crash_check .` produced the same counts with Python assertions disabled. Separate tests kill checkpoint workers during data replay and after WAL replacement. These results cover process death at the tested boundaries. They cannot establish power-loss behavior, device cache reliability or arbitrary media corruption. See entry 118 for the measured two-page commit component. No whole-harness latency target was inferred from the fault counts.

## 010 · Benchmark runner and header baseline

Run `PYTHONPATH=. python3 bench/header_perf.py` on Linux. A single thread repeatedly decodes the same warm, empty 4,096-byte page. CPython 3.14.4, Intel Core i7-10750H, Linux 7.0.0-48-generic, nine trials of 10,000 calls. Each implementation checks a prebuilt fixture before timing starts.

| Current ns/op | Practical ns/op | Ideal proxy ns/op | Practical / ideal | Current / practical |
| ---: | ---: | ---: | ---: | ---: |
| 583.24 (571.99–593.82) | 608.22 (591.65–636.33) | 95.09 (93.08–98.60) | 15.6% | 104.3% |

The practical comparison decodes the fields directly, checks region bounds and returns the same named tuple. The optimistic proxy only unpacks four integers. None of these paths scans any slots. The measured data support retaining the current reader. All three operations take constant time and additional space with respect to page occupancy.

## 011 · Read a record by slot

Read slot zero from warm immutable 4 KiB pages and return an owned bytes value. The round-trip test recovers the bytes inserted at the returned slot.

Reproduce with `PYTHONPATH=. python3 bench/read_record_perf.py`. Run `python3 -m unittest discover -s tests -v` for the 12 tests.

The ideal proxy copies at a known offset and skips both header and slot validation. The practical reader unpacks the header directly and checks bounds before slicing. Address lookup takes constant time in the slot count and copying a payload takes time and result space proportional to its length. Timings include the reader and copy, with fixture construction outside the timed loop.

```text
Warm reused 4096-byte immutable page, slot 0, 64-byte payload
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 10000 × 1 ops per trial
current: 1239.13 ns/op (range 1224.43–1266.87)
practical: 808.60 ns/op (range 777.36–829.36)
ideal: 58.93 ns/op (range 56.60–59.80)
Practical / ideal throughput: 7.3%
Current / practical throughput: 65.3%
Warm reused 4096-byte immutable page, slot 0, 4076-byte payload
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 10000 × 1 ops per trial
current: 1384.84 ns/op (range 1374.39–1438.46)
practical: 920.65 ns/op (range 906.87–940.01)
ideal: 156.73 ns/op (range 156.42–173.72)
Practical / ideal throughput: 17.0%
Current / practical throughput: 66.5%
```

## Reading the measurements from entry 012 onward

Use a checkout of the commit that added the entry. Run its command from the repository root. The test command for every entry is `python3 -m unittest discover -s tests -v`. One untimed warm-up precedes nine shuffled trials. Times cover the named operations and loop overhead. Fixture setup is outside the clock. The ideal column is an optimistic proxy for part of the work. When the runner prints Q1, the practical estimate is the third-fastest of nine trial averages with all production checks enabled. That estimates favorable, repeatable conditions on the current implementation. It gives no guarantee of sustainable throughput or of the fastest possible Python implementation. The two throughput ratios compare practical to proxy and current to practical. Subtract a ratio from 100% for its shortfall. Differences within the trial spread may reflect scheduling noise.

File workloads use temporary files under the working directory on ext4/NVMe. Unless stated otherwise they exercise the warm Linux page cache, with no durability sync in the timed operation. Each command prints hardware, kernel, Python, concurrency and repetition counts.

## 012 · Check record ownership and malformed slots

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

## 013 · Read complete pages at fixed offsets

Handle interrupted reads, short transfers and truncated pages while preserving the file cursor. 15 tests passed.

One warm 4 KiB read at offset 4096. The proxy returns raw bytes from a single pread without assembling a mutable frame or checking its length. Time and storage grow with frame size.

```sh
python3 -m bench.measure 'Read complete pages at fixed offsets' 'import os,tempfile; from pydb_vm.io_layer import pager; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); data=bytes(4096); os.pwrite(fd,data,4096)' 'pager.read_page(fd,1)' 'os.pread(fd,4096,4096)' -n 1000 -g 1
```

```text
Read complete pages at fixed offsets
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1347.08 ns/op (range 1294.66–1423.37)
ideal: 686.58 ns/op (range 675.00–702.73)
practical estimate (observed Q1): 1329.93 ns/op
Practical / ideal throughput: 51.6%
Current / practical throughput: 98.7%
```

## 014 · Write complete pages at fixed offsets

Retry short and interrupted writes and reject a stalled write. Tests check adjacent pages and the file cursor. 18 tests passed.

Overwrite one warm 4 KiB page at offset 4096. A single unchecked pwrite skips validation and retries. The memoryview avoids copying the unwritten suffix in Python.

```sh
python3 -m bench.measure 'Write complete pages at fixed offsets' 'import os,tempfile; from pydb_vm.io_layer import pager; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); data=bytes(4096); os.pwrite(fd,data,4096)' 'pager.write_page(fd,1,data)' 'os.pwrite(fd,data,4096)' -n 1000 -g 1
```

```text
Write complete pages at fixed offsets
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1282.67 ns/op (range 1237.00–1338.07)
ideal: 745.63 ns/op (range 704.99–772.62)
practical estimate (observed Q1): 1278.04 ns/op
Practical / ideal throughput: 58.3%
Current / practical throughput: 99.6%
```

## 015 · Serialize file writers with flock

Hold an exclusive advisory lock across a writer context and release the descriptor on exit. Verify a concurrent reader and a blocked second writer. 19 tests passed.

Open and close the same existing empty file without contention. The proxy skips locking and the Python context manager. Under contention, time spent waiting for the other writer can dominate.

```sh
python3 -m bench.measure 'Serialize file writers with flock' 'import os,tempfile; from pydb_vm.io_layer.pager import open_page_file; f=tempfile.NamedTemporaryFile(dir="."); path=f.name' 'with open_page_file(path,writable=True): pass' 'os.close(os.open(path,os.O_RDWR))' -n 1000 -g 1
```

```text
Serialize file writers with flock
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 5880.82 ns/op (range 5681.06–9448.70)
ideal: 3115.06 ns/op (range 3046.60–5261.04)
practical estimate (observed Q1): 5739.74 ns/op
Practical / ideal throughput: 54.3%
Current / practical throughput: 97.6%
```

## 016 · Allocate aligned pages across reopen

Assign page IDs from the aligned file length. Reject a partial trailing frame and truncate an incomplete append after a write error. 21 tests passed.

Append a first 4 KiB page to a fresh empty file per group. The proxy writes a prebuilt page at a known offset and skips length lookup, initialization and error handling.

```sh
python3 -m bench.measure 'Allocate aligned pages across reopen' 'import os,tempfile; from pydb_vm.io_layer import pager; from pydb_vm.io_layer.page import empty_page; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); data=empty_page(0)' 'pager.allocate_page(fd)' 'os.pwrite(fd,data,0)' -n 1 -g 128
```

```text
Allocate aligned pages across reopen
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 128 groups × 1 × 1 ops per trial
current: 15724.66 ns/op (range 14525.01–16806.89)
ideal: 7901.63 ns/op (range 7265.70–8075.24)
practical estimate (observed Q1): 14562.18 ns/op
Practical / ideal throughput: 54.3%
Current / practical throughput: 92.6%
```

## 017 · Append records to a heap file

Reuse free space on the last page or allocate another page. Recover a stored record after reopening the file. 22 tests passed.

Append one 64-byte row to a new empty file per group. The proxy writes an already encoded page once. The engine allocates and then writes the populated frame. This measures file-cache work before durable logging.

```sh
python3 -m bench.measure 'Append records to a heap file' 'import os,tempfile; from pydb_vm.io_layer import heap; from pydb_vm.io_layer.page import empty_page,insert_record; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); payload=bytes(64); data=empty_page(0); insert_record(data,payload)' 'heap.append_record(fd,payload)' 'os.pwrite(fd,data,0)' -n 1 -g 128
```

```text
Append records to a heap file
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 128 groups × 1 × 1 ops per trial
current: 22859.62 ns/op (range 21567.00–24554.65)
ideal: 7662.83 ns/op (range 7487.49–7964.92)
practical estimate (observed Q1): 22440.11 ns/op
Practical / ideal throughput: 34.1%
Current / practical throughput: 98.2%
```

## 018 · Scan heap records in physical order

Read one page at a time. Compare the entire reopened scan with the input and reject a mismatched page ID when the scan reaches it. 23 tests passed.

Scan a single warm page holding one 64-byte row. The proxy assumes its location and skips page-count, header and slot checks. Streaming needs one frame plus the current record, while this measurement also materializes the one-row result.

```sh
python3 -m bench.measure 'Scan heap records in physical order' 'import os,tempfile; from pydb_vm.io_layer import heap; from pydb_vm.io_layer.page import empty_page,insert_record; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); payload=bytes(64); data=empty_page(0); insert_record(data,payload); os.pwrite(fd,data,0)' 'list(heap.scan_records(fd))' '[os.pread(fd,4096,0)[-64:]]' -n 1000 -g 1
```

```text
Scan heap records in physical order
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 8268.26 ns/op (range 7856.60–13315.07)
ideal: 709.09 ns/op (range 685.29–1260.38)
practical estimate (observed Q1): 7943.22 ns/op
Practical / ideal throughput: 8.9%
Current / practical throughput: 96.1%
```

## 019 · Insert and scan binary records from the CLI

Round-trip binary, empty and exact-fit records through separate CLI processes and report malformed input with its line number. 24 tests passed.

Launch one subprocess per scan of a warm single-row file. The proxy starts Python and prints the same 128 hex digits from known bytes. It skips CLI parsing and the file read. The reported unit includes process startup and captured output.

```sh
python3 -m bench.measure 'Insert and scan binary records from the CLI' 'import subprocess,sys,tempfile; from pydb_vm.io_layer.heap import append_record; f=tempfile.NamedTemporaryFile(dir="."); append_record(f.fileno(),bytes(64)); argv=[sys.executable,"-m","pydb_vm","scan",f.name]' 'subprocess.check_output(argv)' 'subprocess.check_output([sys.executable,"-c","print(bytes(64).hex())"])' -n 1 -g 2
```

```text
Insert and scan binary records from the CLI
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 2 groups × 1 × 1 ops per trial
current: 55555876.50 ns/op (range 54210423.00–59946760.01)
ideal: 16495460.50 ns/op (range 15479149.50–18715211.99)
practical estimate (observed Q1): 55265287.50 ns/op
Practical / ideal throughput: 29.8%
Current / practical throughput: 99.5%
```

## 020 · Pin pages in a bounded buffer pool

Share a resident frame across nested readers and release pins on exceptions. 25 tests passed.

Read a single byte on a warm 4 KiB hit. Direct access skips pinning, view lifetime and error handling. At most 8,192 frame slots are admitted.

```sh
python3 -m bench.measure 'Pin pages in a bounded buffer pool' 'import tempfile,os; from pydb_vm.buffer.pool import BufferPool; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); f.truncate(4096); pool=BufferPool(fd,1)
with pool.pin(0): pass' 'with pool.pin(0) as page: page[0]' 'pool.frames[0].data[0]' -n 1000 -g 1
```

```text
Pin pages in a bounded buffer pool
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1678.69 ns/op (range 1610.20–1716.62)
ideal: 51.49 ns/op (range 49.60–54.68)
practical estimate (observed Q1): 1650.51 ns/op
Practical / ideal throughput: 3.1%
Current / practical throughput: 98.3%
```

## 021 · Choose unpinned LRU-2 victims

Prefer one-touch pages, then the oldest second-to-last access. Preserve residents if an incoming read fails. 26 tests passed.

Select among 64 resident frames, 13 pinned. The proxy reads a preselected victim and omits history maintenance and the linear search. No I/O is timed.

```sh
python3 -m bench.measure 'Choose unpinned LRU-2 victims' 'from pydb_vm.buffer.pool import BufferPool, Frame
pool=BufferPool(-1,64)
for k in range(64):
    pool.frames[k]=Frame(bytearray(4096), pins=int(k%5==0), previous=0 if k%3==0 else k, latest=64+k)
expected=(3,)
assert pool._victim()==expected[0]' 'pool._victim()' 'expected[0]' -n 1000 -g 1
```

```text
Choose unpinned LRU-2 victims
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 12220.32 ns/op (range 12120.94–13554.70)
ideal: 13.85 ns/op (range 13.72–31.16)
practical estimate (observed Q1): 12213.49 ns/op
Practical / ideal throughput: 0.1%
Current / practical throughput: 99.9%
```

## 022 · Flush dirty frames before eviction

Flush one modified page and refuse to write pinned dirty data. 27 tests passed.

Repeated overwrite of a single 4 KiB frame. One raw pwrite skips pins, bookkeeping and retries.

```sh
python3 -m bench.measure 'Flush dirty frames before eviction' 'import tempfile,os; from pydb_vm.buffer.pool import BufferPool; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); f.truncate(4096); pool=BufferPool(fd,1)
with pool.pin(0): pass
with pool.pin(0,write=True) as page: page[-1]=42
frame=pool.frames[0]' 'frame.dirty=True; pool.flush()' 'os.pwrite(fd,frame.data,0)' -n 1000 -g 1
```

```text
Flush dirty frames before eviction
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1548.88 ns/op (range 1464.11–1625.87)
ideal: 732.27 ns/op (range 672.58–764.96)
practical estimate (observed Q1): 1535.58 ns/op
Practical / ideal throughput: 47.7%
Current / practical throughput: 99.1%
```

## 023 · Check log coverage before dirty writes

Inject log and page write failures and verify that retry preserves the dirty victim. 28 tests passed.

Repeated overwrite of a single 4 KiB frame. One raw pwrite skips pins, bookkeeping and retries. The callback checks an already durable LSN. This timing excludes log sync.

```sh
python3 -m bench.measure 'Check log coverage before dirty writes' 'import tempfile,os; from pydb_vm.buffer.pool import BufferPool; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); f.truncate(4096); pool=BufferPool(fd,1)
with pool.pin(0): pass
with pool.pin(0,write=True) as page: page[-1]=42
frame=pool.frames[0]
def barrier(key,image):
    if int.from_bytes(image[4:12],"little")>7: raise RuntimeError
pool.before_write=barrier' 'frame.dirty=True; pool.flush()' 'os.pwrite(fd,frame.data,0)' -n 1000 -g 1
```

```text
Check log coverage before dirty writes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 2444.38 ns/op (range 2259.47–2535.93)
ideal: 761.46 ns/op (range 705.27–795.63)
practical estimate (observed Q1): 2405.36 ns/op
Practical / ideal throughput: 31.7%
Current / practical throughput: 98.4%
```

## 024 · Track cold pages in access order

Keep one-touch frames in arrival order and skip pinned entries during eviction. 29 tests passed.

Select from 256 warm one-touch frames. The proxy assumes the winner is known. The first eligible frame now ends the search. An entirely hot pool still requires a scan.

```sh
python3 -m bench.measure 'Track cold pages in access order' 'import tempfile,os; from pydb_vm.buffer.pool import BufferPool; f=tempfile.TemporaryFile(dir="."); fd=f.fileno()
f.truncate(256*4096)
pool=BufferPool(fd,256)
for key in range(256):
    with pool.pin(key): pass
expected=(0,)
assert pool._victim()==expected[0]' 'pool._victim()' 'expected[0]' -n 1000 -g 1
```

```text
Track cold pages in access order
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 185.25 ns/op (range 178.86–212.44)
ideal: 13.99 ns/op (range 13.57–14.29)
practical estimate (observed Q1): 179.07 ns/op
Practical / ideal throughput: 7.8%
Current / practical throughput: 96.7%
```

## 025 · Count cache hits and peak occupancy

Check the hit, miss, eviction and resident-frame counts with a small pool. 30 tests passed.

A warm 4 KiB hit reads one byte under a scoped pin. Direct byte access omits view creation, pin accounting, history and counters.

```sh
python3 -m bench.measure 'Count cache hits and peak occupancy' 'import tempfile,os; from pydb_vm.buffer.pool import BufferPool; f=tempfile.TemporaryFile(dir="."); fd=f.fileno(); f.truncate(4096); pool=BufferPool(fd,1)
with pool.pin(0): pass' 'with pool.pin(0) as page: page[0]' 'pool.frames[0].data[0]' -n 1000 -g 1
```

```text
Count cache hits and peak occupancy
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1875.86 ns/op (range 1786.93–1944.05)
ideal: 51.35 ns/op (range 49.38–58.97)
practical estimate (observed Q1): 1842.36 ns/op
Practical / ideal throughput: 2.8%
Current / practical throughput: 98.2%
```

## 026 · Encode and verify CRC32 log frames

Round-trip a page and commit marker. Reject bad tags, lengths and bit flips. 31 tests passed.

Decode a warm 4,116-byte image. The checksum-only proxy skips header and trailer decoding, checks and the 4 KiB payload copy.

```sh
python3 -m bench.measure 'Encode and verify CRC32 log frames' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)' 'w.decode_frame(raw)' 'w.crc32(memoryview(raw)[:-4])' -n 1500 -g 1
```

```text
Encode and verify CRC32 log frames
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1500 × 1 ops per trial
current: 3224.25 ns/op (range 3020.94–5811.25)
ideal: 1931.12 ns/op (range 1795.35–3617.97)
practical estimate (observed Q1): 3078.30 ns/op
Practical / ideal throughput: 62.7%
Current / practical throughput: 95.5%
```

## 027 · Read complete log frames by offset

Retry short positional reads and recognize an incomplete final frame. 32 tests passed.

Read the first 4,116 bytes of a warm log. One pread skips length discovery, retries, CRC and deserialization.

```sh
python3 -m bench.measure 'Read complete log frames by offset' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
os.pwrite(fd,tx,0)' 'w.read_frame_at(fd,0)' 'os.pread(fd,4116,0)' -n 500 -g 1
```

```text
Read complete log frames by offset
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 500 × 1 ops per trial
current: 5950.76 ns/op (range 5762.27–6041.53)
ideal: 645.42 ns/op (range 627.37–660.63)
practical estimate (observed Q1): 5884.47 ns/op
Practical / ideal throughput: 11.0%
Current / practical throughput: 98.9%
```

## 028 · Identify committed WAL boundaries

Verify increasing LSNs and page counts. Hide the final incomplete group. 33 tests passed.

Scan one image and marker. A single warm read of all 4,136 bytes skips CRC and transaction validation.

```sh
python3 -m bench.measure 'Identify committed WAL boundaries' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
os.pwrite(fd,tx,0)' 'list(w.committed_transactions(fd))' 'os.pread(fd,4136,0)' -n 300 -g 1
```

```text
Identify committed WAL boundaries
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 12915.60 ns/op (range 12706.31–15981.08)
ideal: 700.74 ns/op (range 671.70–792.16)
practical estimate (observed Q1): 12786.64 ns/op
Practical / ideal throughput: 5.5%
Current / practical throughput: 99.0%
```

## 029 · Reopen writers at the last commit

Discard an incomplete tail before reuse. Retain the last complete commit LSN. 35 tests passed.

Reopen on an intact 4,136-byte prefix. A raw warm read skips frame validation, file length and state initialization. No truncation on this path.

```sh
python3 -m bench.measure 'Reopen writers at the last commit' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
os.pwrite(fd,tx,0)' 'w.WalWriter(fd)' 'os.pread(fd,4136,0)' -n 300 -g 1
```

```text
Reopen writers at the last commit
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 21133.91 ns/op (range 15429.63–27918.12)
ideal: 1012.91 ns/op (range 633.09–1100.61)
practical estimate (observed Q1): 15924.95 ns/op
Practical / ideal throughput: 6.4%
Current / practical throughput: 75.4%
```

## 030 · Sync page images before acknowledging commit

Stamp copies with consecutive LSNs, check one successful log sync and require reopen after a page ID mismatch. Short writes were tested in 029 and a failed database sync in 032. 36 tests passed.

Append and fsync one 4,136-byte transaction on an empty file. The proxy issues one write of precomputed bytes and fsync, skipping validation, stamping, framing and retries. Sync latency depends on storage and background traffic.

```sh
python3 -m bench.measure 'Sync page images before acknowledging commit' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
writer=w.WalWriter(fd)' 'writer.commit([(0,page)])' 'os.pwrite(fd,tx,0); os.fsync(fd)' -n 1 -g 8
```

```text
Sync page images before acknowledging commit
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 8 groups × 1 × 1 ops per trial
current: 623870.37 ns/op (range 610461.12–664519.00)
ideal: 606549.50 ns/op (range 596826.62–629221.13)
practical estimate (observed Q1): 617460.25 ns/op
Practical / ideal throughput: 98.2%
Current / practical throughput: 99.0%
```

## 031 · Replay verified page images

Reject mismatched IDs or LSNs and replay only fully validated groups. Repeating replay leaves the same data. 37 tests passed.

One 4 KiB redo, no sync. A known after-image write omits both passes over the warm WAL and all verification.

```sh
python3 -m bench.measure 'Replay verified page images' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
os.pwrite(fd,tx,0)
db=tempfile.TemporaryFile(dir="."); target=db.fileno(); db.truncate(4096)' 'w.replay(fd,target)' 'os.pwrite(target,page,0)' -n 150 -g 1
```

```text
Replay verified page images
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 150 × 1 ops per trial
current: 27219.01 ns/op (range 25416.05–28118.72)
ideal: 768.05 ns/op (range 744.00–800.58)
practical estimate (observed Q1): 27061.61 ns/op
Practical / ideal throughput: 2.8%
Current / practical throughput: 99.4%
```

## 032 · Checkpoint durable pages before WAL replacement

Sync the database, atomically install the synced LSN anchor and sync its directory. 38 tests passed.

Checkpoint one committed 4 KiB image. Direct database write and fsync omit validation, WAL reads, the durable anchor, rename and directory sync.

```sh
python3 -m bench.measure 'Checkpoint durable pages before WAL replacement' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
d=tempfile.TemporaryDirectory(dir=".")
path=d.name+"/wal"
with open(path,"wb") as log: log.write(tx)
db=tempfile.TemporaryFile(dir=d.name)
target=db.fileno()' 'w.checkpoint(path,target)' 'os.pwrite(target,page,0); os.fsync(target)' -n 1 -g 5
```

```text
Checkpoint durable pages before WAL replacement
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 5 groups × 1 × 1 ops per trial
current: 2099073.40 ns/op (range 2028141.00–2194104.20)
ideal: 650136.80 ns/op (range 628398.00–675348.41)
practical estimate (observed Q1): 2068414.00 ns/op
Practical / ideal throughput: 31.4%
Current / practical throughput: 98.5%
```

## 033 · Persist the WAL name when opening a writer

Open the log and sync its directory before yielding the writer. 39 tests passed.

Existing one-image WAL. The proxy opens and closes the same named file, skipping parent directory fsync and committed-prefix validation.

```sh
python3 -m bench.measure 'Persist the WAL name when opening a writer' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
d=tempfile.TemporaryDirectory(dir=".")
path=d.name+"/wal"
with open(path,"wb") as log: log.write(tx)
db=tempfile.TemporaryFile(dir=d.name)
target=db.fileno()' 'with w.open_wal(path): pass' 'with open(path,"r+b"): pass' -n 25 -g 1
```

```text
Persist the WAL name when opening a writer
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 25 × 1 ops per trial
current: 99522.80 ns/op (range 94203.00–138127.40)
ideal: 9253.28 ns/op (range 8866.84–16043.12)
practical estimate (observed Q1): 97578.88 ns/op
Practical / ideal throughput: 9.5%
Current / practical throughput: 98.0%
```

## 034 · Kill writers at three commit boundaries

Kill a writer after one image, inside a commit marker and after sync. Verify the recovered outcomes separately from the commit timing. 40 tests passed.

Append and fsync one 4,136-byte transaction on an empty file. The proxy issues one write of precomputed bytes and fsync, skipping validation, stamping, framing and retries. Sync latency depends on storage and background traffic.

```sh
python3 -m bench.measure 'Kill writers at three commit boundaries' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
writer=w.WalWriter(fd)' 'writer.commit([(0,page)])' 'os.pwrite(fd,tx,0); os.fsync(fd)' -n 1 -g 8
```

```text
Kill writers at three commit boundaries
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 8 groups × 1 × 1 ops per trial
current: 632869.50 ns/op (range 586116.87–1403702.13)
ideal: 623152.01 ns/op (range 569745.63–813139.88)
practical estimate (observed Q1): 631927.25 ns/op
Practical / ideal throughput: 98.6%
Current / practical throughput: 99.9%
```

## 035 · Kill checkpoint workers around replacement

Interrupt checkpoint processing and kill after replacement. Repeat recovery and check database contents. Timings exclude fault injection. 41 tests passed.

Checkpoint one committed 4 KiB image. Direct database write and fsync omit validation, WAL reads, the durable anchor, rename and directory sync.

```sh
python3 -m bench.measure 'Kill checkpoint workers around replacement' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
d=tempfile.TemporaryDirectory(dir=".")
path=d.name+"/wal"
with open(path,"wb") as log: log.write(tx)
db=tempfile.TemporaryFile(dir=d.name)
target=db.fileno()' 'w.checkpoint(path,target)' 'os.pwrite(target,page,0); os.fsync(target)' -n 1 -g 5
```

```text
Kill checkpoint workers around replacement
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 5 groups × 1 × 1 ops per trial
current: 2207146.59 ns/op (range 2078183.39–3647356.39)
ideal: 647963.01 ns/op (range 625888.60–689812.80)
practical estimate (observed Q1): 2083252.00 ns/op
Practical / ideal throughput: 31.1%
Current / practical throughput: 94.4%
```

## 036 · Share a deterministic WAL crash injector

Require the exact SIGKILL exit status and exercise the reusable child harness. 41 tests passed.

Process latency with one child killed after syncing a page and parent reopening its WAL. Fork, immediate SIGKILL and reap skip the mock, writes, fsync and recovery.

```sh
python3 -m bench.measure 'Share a deterministic WAL crash injector' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
writer=w.WalWriter(fd)
from bench.wal_faults import run_killed, killed_commit
import signal
def stop(): os.kill(os.getpid(), signal.SIGKILL)' 'run_killed(killed_commit,writer,[(0,page)],"synced"); assert w.WalWriter(fd).lsn==2' 'run_killed(stop)' -n 1 -g 3
```

```text
Share a deterministic WAL crash injector
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 3 groups × 1 × 1 ops per trial
current: 3426601.00 ns/op (range 3166226.01–3866431.01)
ideal: 1616104.99 ns/op (range 1514369.66–2172186.66)
practical estimate (observed Q1): 3308053.99 ns/op
Practical / ideal throughput: 48.9%
Current / practical throughput: 96.5%
```

## 037 · Verify ten thousand transactions under SIGKILL

Verify 9,897 acknowledged commits and 38 synced but unacknowledged groups after process death. Both pages of all 65 interrupted groups stayed absent. 41 tests passed.

Append and fsync one 4,136-byte transaction on an empty file. The proxy issues one write of precomputed bytes and fsync, skipping validation, stamping, framing and retries. Sync latency depends on storage and background traffic. The latency ratios refer to this commit component. The separate seed-513 acceptance test uses two pages per attempt with randomized payloads and kill points. One wall-clock run cannot establish an end-to-end target. SIGKILL leaves the OS page cache intact and does not test power loss.

```sh
python3 -m bench.measure 'Verify ten thousand transactions under SIGKILL' 'from pydb_vm.io_layer import wal as w
import os, tempfile
page=bytes(4)+(1).to_bytes(8,"little")+bytes(4084)
raw=w.frame(w.IMAGE,1,0,page)
tx=raw+w.frame(w.COMMIT,2,1)
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
writer=w.WalWriter(fd)' 'writer.commit([(0,page)])' 'os.pwrite(fd,tx,0); os.fsync(fd)' -n 1 -g 8
```

```text
Verify ten thousand transactions under SIGKILL
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 8 groups × 1 × 1 ops per trial
current: 643000.25 ns/op (range 628507.75–680229.13)
ideal: 623985.00 ns/op (range 618322.63–1398890.24)
practical estimate (observed Q1): 642055.50 ns/op
Practical / ideal throughput: 97.2%
Current / practical throughput: 99.9%
Acceptance command: python3 -m bench.wal_crash_check .
10000 attempts, 103 kills, 9935 complete transactions verified
Wall time including verification and cleanup: 19.63 s (single run).
```

## 038 · Encode linked overflow chunks

Check binary payload lengths, page identities and terminal links. 42 tests passed.

One warm terminal chunk, 64 B. Proxy copies from known bounds.

```sh
python3 -m bench.measure 'Encode linked overflow chunks' 'from pydb_vm.io_layer.overflow import CHUNK, overflow_page, read_chunk
raw = bytes(overflow_page(3, None, b"x"*64))
pass' 'read_chunk(raw, 3)' '(None, raw[CHUNK.size:CHUNK.size+64])' -n 300 -g 1
```

```text
Encode linked overflow chunks
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 812.66 ns/op (range 800.58–912.89)
ideal: 119.07 ns/op (range 117.59–122.63)
practical estimate (observed Q1): 810.59 ns/op
Practical / ideal throughput: 14.7%
Current / practical throughput: 99.7%
```

## 039 · Validate overflow chains while streaming

Detect dangling links, inconsistent totals and cycles using the expected length and page count. 43 tests passed.

Two known in-memory chunks. Proxy uses constant offsets and skips traversal checks.

```sh
python3 -m bench.measure 'Validate overflow chains while streaming' 'from pydb_vm.io_layer.overflow import CHUNK, CAPACITY, overflow_page, chain_chunks
pages = [bytes(overflow_page(0, 1, bytes(CAPACITY))), bytes(overflow_page(1, None, b"y"))]
pass' 'b'"'"''"'"'.join(chain_chunks(0, CAPACITY+1, pages.__getitem__, 2))' 'pages[0][CHUNK.size:] + pages[1][CHUNK.size:CHUNK.size+1]' -n 300 -g 1
```

```text
Validate overflow chains while streaming
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 2922.56 ns/op (range 2885.34–3051.76)
ideal: 370.50 ns/op (range 364.70–393.16)
practical estimate (observed Q1): 2891.39 ns/op
Practical / ideal throughput: 12.8%
Current / practical throughput: 98.9%
```

## 040 · Index a committed snapshot on disk

Resolve page IDs against a fixed WAL prefix with a sparse temporary file. Check earlier views after later commits. 44 tests passed.

One committed warm WAL page, 4 KiB. Proxy knows exact byte address.

```sh
python3 -m bench.measure 'Index a committed snapshot on disk' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)
pass' 'base.read(0)' 'bytearray(os.pread(wal.fileno(), 4096, 16))' -n 300 -g 1
```

```text
Index a committed snapshot on disk
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 4910.82 ns/op (range 4563.43–5517.98)
ideal: 1921.51 ns/op (range 1751.58–2345.82)
practical estimate (observed Q1): 4661.56 ns/op
Practical / ideal throughput: 41.2%
Current / practical throughput: 94.9%
```

## 041 · Stage private page versions on disk

Store repeated updates to a page in the same private slot. Verify they stay invisible outside the transaction. 45 tests passed.

One staged 4 KiB page, hot file cache. Proxy skips sparse-index lookup.

```sh
python3 -m bench.measure 'Stage private page versions on disk' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

tx.write(0, empty_page(0))
pass' 'tx.read(0)' 'bytearray(os.pread(stage.fileno(), 4096, 0))' -n 300 -g 1
```

```text
Stage private page versions on disk
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 2518.35 ns/op (range 2372.52–4968.60)
ideal: 969.66 ns/op (range 884.33–1829.91)
practical estimate (observed Q1): 2481.61 ns/op
Practical / ideal throughput: 39.1%
Current / practical throughput: 98.5%
```

## 042 · Stream allocated pages to the WAL

Assign fresh page IDs and publish distinct staged images as a group. 46 tests passed.

Allocate one 4 KiB page. Proxy writes the prebuilt image only.

```sh
python3 -m bench.measure 'Stream allocated pages to the WAL' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

ready = empty_page(1)
os.ftruncate(stage.fileno(),0); os.ftruncate(index.fileno(),0); tx=Transaction(base,stage.fileno(),index.fileno())' 'tx.allocate()' 'os.pwrite(stage.fileno(), ready, 0)' -n 1 -g 40
```

```text
Stream allocated pages to the WAL
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 40 groups × 1 × 1 ops per trial
current: 32459.00 ns/op (range 29530.08–38092.60)
ideal: 9394.62 ns/op (range 7620.03–11513.27)
practical estimate (observed Q1): 29897.95 ns/op
Practical / ideal throughput: 31.4%
Current / practical throughput: 92.1%
```

## 043 · Open read snapshots under shared locks

Hold checkpoint exclusion across a read view, including databases without a log. 47 tests passed.

Open/read/close one-page legacy snapshot. Proxy skips locks, lookup and lifecycle.

```sh
python3 -m bench.measure 'Open read snapshots under shared locks' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.database import Database
database = Database(path)
path.write_bytes(empty_page(0))

f=path.open('"'"'rb'"'"')
pass' 'with database.snapshot() as view: view.read(0)' 'bytearray(os.pread(f.fileno(),4096,0))' -n 300 -g 1
```

```text
Open read snapshots under shared locks
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 186845.11 ns/op (range 168161.75–208277.80)
ideal: 985.97 ns/op (range 955.26–1100.99)
practical estimate (observed Q1): 174974.61 ns/op
Practical / ideal throughput: 0.6%
Current / practical throughput: 93.6%
```

## 044 · Publish transactions under a single writer lock

Use flock to serialize writers and protect the WAL boundary. Keep a reader open across a successful commit and a rollback. 48 tests passed.

One checked named one-page transaction. Proxy syncs identical known final WAL bytes, skipping staging, checks and locking.

```sh
python3 -m bench.measure 'Publish transactions under a single writer lock' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.database import Database
database = Database(path)
path.write_bytes(empty_page(0))

from pydb_vm.io_layer.wal import IMAGE, COMMIT, frame
page=empty_page(0)
after=bytearray(page)
after[4:12]=(1).to_bytes(8,'"'"'little'"'"')
raw=frame(IMAGE,1,0,after) + frame(COMMIT,2,1)
lfile=database.log.open("w+b")
logfd=lfile.fileno()
os.ftruncate(logfd,0)' 'with database.transaction() as tx: tx.write(0, page)' 'os.pwrite(logfd, raw, 0); os.fsync(logfd)' -n 1 -g 12
```

```text
Publish transactions under a single writer lock
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 12 groups × 1 × 1 ops per trial
current: 1694838.25 ns/op (range 1617321.16–2815206.58)
ideal: 673109.75 ns/op (range 596172.84–686386.75)
practical estimate (observed Q1): 1676039.75 ns/op
Practical / ideal throughput: 40.2%
Current / practical throughput: 98.9%
```

## 045 · Tag heap rows without widening slots

Encode the storage kind in spare length bits. Test tagged and ordinary payloads on one page. 49 tests passed.

One tagged 80-byte body. Proxy copies prelocated envelope without slot validation.

```sh
python3 -m bench.measure 'Tag heap rows without widening slots' 'from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.heap_row import VERSION, INLINE, entry, put
page = empty_page(0)
payload = b"x"*64
put(page, INLINE, VERSION.pack(3, 0) + payload)
pass' 'entry(page,0)' '(INLINE,bytes(memoryview(page)[-80:]))' -n 300 -g 1
```

```text
Tag heap rows without widening slots
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 2424.61 ns/op (range 1615.82–3147.96)
ideal: 388.63 ns/op (range 370.50–682.11)
practical estimate (observed Q1): 1633.30 ns/op
Practical / ideal throughput: 23.8%
Current / practical throughput: 67.4%
```

## 046 · Check visibility against row lifetimes

Read inline data only for visible birth and death versions. 50 tests passed.

One visible 64-byte row at xmin 3. Proxy copies known payload; skips xmin/xmax and slot checks.

```sh
python3 -m bench.measure 'Check visibility against row lifetimes' 'from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.heap_row import VERSION, INLINE, entry, put
page = empty_page(0)
payload = b"x"*64
put(page, INLINE, VERSION.pack(3, 0) + payload)

from pydb_vm.io_layer.heap_row import row_at
from types import SimpleNamespace
view=SimpleNamespace(lsn=3)
pass' 'row_at(view,page,0)' 'bytes(memoryview(page)[-64:])' -n 300 -g 1
```

```text
Check visibility against row lifetimes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 4259.95 ns/op (range 4017.80–4359.47)
ideal: 630.84 ns/op (range 600.84–655.27)
practical estimate (observed Q1): 4038.92 ns/op
Practical / ideal throughput: 15.6%
Current / practical throughput: 94.8%
```

## 047 · Validate heap directory links

Reject malformed directory headers and invalid forward links. 51 tests passed.

One in-memory root directory header. Proxy only decodes fixed fields.

```sh
python3 -m bench.measure 'Validate heap directory links' 'from pydb_vm.io_layer.table import ROOT, DIRECTORY, directory_fields, directory_page
page=directory_page(1,ROOT)
pass' 'directory_fields(page,1,ROOT,3)' 'DIRECTORY.unpack_from(page)' -n 300 -g 1
```

```text
Validate heap directory links
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 459.06 ns/op (range 399.94–681.89)
ideal: 172.66 ns/op (range 167.01–333.82)
practical estimate (observed Q1): 416.45 ns/op
Practical / ideal throughput: 41.5%
Current / practical throughput: 90.7%
```

## 048 · Create persistent heap directories

Reopen an empty heap by its root page and iterate the directory chain. 52 tests passed.

Visit the only directory in a staged heap. Proxy skips directory decode, checks and iteration.

```sh
python3 -m bench.measure 'Create persistent heap directories' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

from pydb_vm.io_layer.table import Heap, DIRECTORY, SPACE
heap = Heap.create(tx)
pass' 'next(heap.directories())' 'tx.read(heap.root)' -n 300 -g 1
```

```text
Create persistent heap directories
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 3364.48 ns/op (range 3312.41–5695.53)
ideal: 2606.31 ns/op (range 2495.25–4244.90)
practical estimate (observed Q1): 3333.38 ns/op
Practical / ideal throughput: 78.2%
Current / practical throughput: 99.1%
```

## 049 · Track available space by heap page

Use free-byte counts to allocate a second page, then fit a smaller record exactly into the gap on the first page. 53 tests passed.

Find space for 64 bytes plus slot. Proxy decodes a known entry on cached directory bytes.

```sh
python3 -m bench.measure 'Track available space by heap page' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

from pydb_vm.io_layer.table import Heap, DIRECTORY, SPACE
heap = Heap.create(tx)

heap._store_entry(0, b"x")
directory=tx.read(heap.root)
pass' 'heap._space(68)' 'SPACE.unpack_from(directory,DIRECTORY.size)' -n 300 -g 1
```

```text
Track available space by heap page
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 4384.16 ns/op (range 4131.64–4865.71)
ideal: 132.50 ns/op (range 126.12–189.62)
practical estimate (observed Q1): 4317.28 ns/op
Practical / ideal throughput: 3.1%
Current / practical throughput: 98.5%
```

## 050 · Append and scan versioned rows

Read inline rows after reopening and verify rollback isolation. 54 tests passed.

Scan one live 64-byte row. Proxy uses its known page, slot and payload bounds.

```sh
python3 -m bench.measure 'Append and scan versioned rows' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

from pydb_vm.io_layer.table import Heap, DIRECTORY, SPACE
heap = Heap.create(tx)

rid=heap.append(b"x"*64)
data=tx.read(rid[0])
pass' 'list(heap.scan())' '[(rid,bytes(memoryview(data)[-64:]))]' -n 300 -g 1
```

```text
Append and scan versioned rows
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 20115.34 ns/op (range 12177.39–24341.15)
ideal: 725.67 ns/op (range 690.77–873.86)
practical estimate (observed Q1): 19410.04 ns/op
Practical / ideal throughput: 3.7%
Current / practical throughput: 96.5%
```

## 051 · Round trip long rows across overflow pages

Chain the bytes of a long row and recover the exact original binary payload. 55 tests passed.

Copy 9,000 bytes from three chunks. Proxy joins prelocated in-memory slices, skipping reads and visibility checks.

```sh
python3 -m bench.measure 'Round trip long rows across overflow pages' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

from pydb_vm.io_layer.table import Heap, DIRECTORY, SPACE
heap = Heap.create(tx)

from pydb_vm.io_layer.heap_row import row_at
from pydb_vm.io_layer.overflow import CAPACITY
payload=b"z"*9000
rid=heap.append(payload)
slices=[memoryview(payload)[i:i+CAPACITY] for i in range(0,len(payload),CAPACITY)]
pass' 'row_at(tx,tx.read(rid[0]),rid[1])' 'b'"'"''"'"'.join(slices)' -n 300 -g 1
```

```text
Round trip long rows across overflow pages
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 20736.79 ns/op (range 19159.86–32481.15)
ideal: 273.71 ns/op (range 245.52–425.78)
practical estimate (observed Q1): 20045.30 ns/op
Practical / ideal throughput: 1.4%
Current / practical throughput: 96.7%
```

## 052 · Recycle overflow pages with a free list

Return a released page to the same heap and verify subsequent allocation reuses it. 56 tests passed.

Pop/push one reusable overflow block. Proxy only flips its two known root-head values.

```sh
python3 -m bench.measure 'Recycle overflow pages with a free list' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

from pydb_vm.io_layer.table import Heap, DIRECTORY, SPACE
heap = Heap.create(tx)

from pydb_vm.io_layer.table import END,FREE_HEAD
n=heap._reserve_chunk()
heap._release_chunk(n)
pos=tx._position(heap.root)-1+FREE_HEAD
head=n.to_bytes(8,'"'"'little'"'"')
end=END.to_bytes(8,'"'"'little'"'"')
pass' 'n=heap._reserve_chunk(); heap._release_chunk(n)' 'os.pwrite(stage.fileno(), end, pos); os.pwrite(stage.fileno(), head, pos)' -n 300 -g 1
```

```text
Recycle overflow pages with a free list
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 18876.29 ns/op (range 17787.51–31279.02)
ideal: 1411.49 ns/op (range 1339.69–2292.93)
practical estimate (observed Q1): 18558.56 ns/op
Practical / ideal throughput: 7.6%
Current / practical throughput: 98.3%
```

## 053 · Compact rows while preserving slot numbers

Replace a removed tuple with a death marker and preserve the surviving record ID. 57 tests passed.

Compact a two-row page. Proxy copies the precomputed final 4 KiB page.

```sh
python3 -m bench.measure 'Compact rows while preserving slot numbers' 'from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.heap_row import VERSION, INLINE, entry, put
page = empty_page(0)
payload = b"x"*64
put(page, INLINE, VERSION.pack(3, 0) + payload)

from pydb_vm.io_layer.heap_row import tombstone
put(page, INLINE, VERSION.pack(4,0)+b"keep")
expected=tombstone(page,0,7)
pass' 'tombstone(page,0,7)' 'bytearray(expected)' -n 300 -g 1
```

```text
Compact rows while preserving slot numbers
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 8871.28 ns/op (range 8676.13–9899.37)
ideal: 209.87 ns/op (range 208.84–328.19)
practical estimate (observed Q1): 8774.70 ns/op
Practical / ideal throughput: 2.4%
Current / practical throughput: 98.9%
```

## 054 · Reclaim inline and overflow space on deletion

Refresh directory free space and verify that surviving inline rows keep their IDs. 58 tests passed.

Stage deletion of one row. Proxy writes known post-delete frame and free-space directory, skipping checks and indexes.

```sh
python3 -m bench.measure 'Reclaim inline and overflow space on deletion' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.io_layer.wal import WalWriter
from pydb_vm.io_layer.snapshot import Snapshot
db, wal, ix = scratch(), scratch(), scratch()
w = WalWriter(wal.fileno())
w.commit([(0, empty_page(0))])
base = Snapshot(db.fileno(), wal.fileno(), ix.fileno(), w.end)

from pydb_vm.io_layer.snapshot import Transaction
stage, index = scratch(), scratch()
tx = Transaction(base, stage.fileno(), index.fileno())

from pydb_vm.io_layer.table import Heap, DIRECTORY, SPACE
heap = Heap.create(tx)

from pydb_vm.io_layer.heap_row import tombstone
rid=heap.append(b"a"*64)
w.commit(tx.images())
fresh_ix=scratch()
new_base=Snapshot(db.fileno(),wal.fileno(),fresh_ix.fileno(),w.end)
compact=tombstone(new_base.read(rid[0]),rid[1],new_base.lsn+1)
from pydb_vm.io_layer.page import read_page_header
mapped=new_base.read(heap.root)
header=read_page_header(compact)
SPACE.pack_into(mapped,DIRECTORY.size,rid[0],header.record_start-16-header.slot_count*4)
os.ftruncate(stage.fileno(),0); os.ftruncate(index.fileno(),0); h=Heap(Transaction(new_base,stage.fileno(),index.fileno()),heap.root)' 'h.delete(rid)' 'os.pwrite(stage.fileno(), compact,0); os.pwrite(stage.fileno(), mapped,4096)' -n 1 -g 15
```

```text
Reclaim inline and overflow space on deletion
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 15 groups × 1 × 1 ops per trial
current: 87927.80 ns/op (range 72988.80–110268.60)
ideal: 10869.14 ns/op (range 8727.94–12515.53)
practical estimate (observed Q1): 77293.00 ns/op
Practical / ideal throughput: 14.1%
Current / practical throughput: 87.9%
```

## 055 · Preserve snapshot reads across page reuse

Hold a snapshot across deletion and reuse of overflow pages, then compare old and new records. 59 tests passed.

Read a 9,000-byte pre-delete snapshot after physical IDs were reused. Proxy joins its prelocated old payload slices.

```sh
python3 -m bench.measure 'Preserve snapshot reads across page reuse' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.database import Database
database = Database(path)
path.write_bytes(empty_page(0))

from pydb_vm.io_layer.table import Heap
from pydb_vm.io_layer.overflow import CAPACITY
from contextlib import ExitStack
payload=b"a"*9000
with database.transaction() as tx:
    h=Heap.create(tx)
    root, rid = h.root, h.append(payload)
stack=ExitStack()
old_heap=Heap(stack.enter_context(database.snapshot()),root)
with database.transaction() as tx:
    h=Heap(tx,root)
    h.delete(rid)
    h.append(b"b"*9000)
slices=[memoryview(payload)[i:i+CAPACITY] for i in range(0,len(payload),CAPACITY)]
pass' 'old_heap.get(rid)' 'b'"'"''"'"'.join(slices)' -n 300 -g 1
```

```text
Preserve snapshot reads across page reuse
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 20593.98 ns/op (range 19602.78–36355.05)
ideal: 280.89 ns/op (range 255.58–476.70)
practical estimate (observed Q1): 19737.68 ns/op
Practical / ideal throughput: 1.4%
Current / practical throughput: 95.8%
```

## 056 · Share bounded frames across snapshot reads

Key the database pool by file identity, version and page ID. Verify independent copies and cross-view hits with a tiny pool. 60 tests passed.

One warm 4 KiB snapshot hit. Direct copy of the known image skips generation checks, pinning, lookup and eviction history.

```sh
python3 -m bench.measure 'Share bounded frames across snapshot reads' 'import os
from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
tmp = TemporaryDirectory(dir=".")
path = Path(tmp.name, "database")
def scratch():
    return TemporaryFile(dir=tmp.name)

from pydb_vm.io_layer.page import empty_page

from pydb_vm.database import Database
database = Database(path)
path.write_bytes(empty_page(0))

from contextlib import ExitStack
stack=ExitStack()
view=stack.enter_context(database.snapshot())
page=view.read(0)
pass' 'view.read(0)' 'bytearray(page)' -n 1000 -g 1
```

```text
Share bounded frames across snapshot reads
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 2590.36 ns/op (range 2429.09–3509.33)
ideal: 210.68 ns/op (range 203.81–418.98)
practical estimate (observed Q1): 2581.66 ns/op
Practical / ideal throughput: 8.2%
Current / practical throughput: 99.7%
```

## 057 · Encode and validate B+ tree nodes

Store signed keys and unsigned record IDs in 4 KiB leaves and add child pointers to branch entries. Check both layouts and reject unordered keys. 61 tests passed.

Decode 32 sorted entries from a warm leaf. The proxy knows the layout and payload span, skipping header checks and the linear ordering check.

```sh
python3 -m bench.measure 'Encode and validate B+ tree nodes' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
node = Node(LEAF, [(i-16, i) for i in range(32)])
frame = node.encode()
layout = ITEM[LEAF]
span = memoryview(frame)[HEADER.size:HEADER.size+32*layout.size]
assert Node.decode(frame, MAX_FANOUT) == Node(LEAF, list(layout.iter_unpack(span)))' 'Node.decode(frame, MAX_FANOUT)' 'Node(LEAF, list(layout.iter_unpack(span)))' -n 1000 -g 1
```

```text
Encode and validate B+ tree nodes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 6701.66 ns/op (range 6545.69–9068.27)
ideal: 1784.13 ns/op (range 1719.04–3142.50)
practical estimate (observed Q1): 6638.35 ns/op
Practical / ideal throughput: 26.9%
Current / practical throughput: 99.1%
```

## 058 · Open persistent B+ tree metadata

Read the fanout, root and free list from the metadata page. Detect a node stored at the wrong physical offset. 62 tests passed.

Open one warm tree and return its root ID. The proxy unpacks a known resident frame, skipping the 4 KiB read, validation and tree wrapper.

```sh
python3 -m bench.measure 'Open persistent B+ tree metadata' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
frame = bytearray(4096)
META.pack_into(frame, 0, 0, 0, b"BPT1", 3, 1, 0)
pages.write(0, frame)
pages.write(1, Node(LEAF, []).encode(1))
assert BPlusTree(pages, 0).root == META.unpack_from(frame)[4]' 'BPlusTree(pages, 0).root' 'META.unpack_from(frame)[4]' -n 1000 -g 1
```

```text
Open persistent B+ tree metadata
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1938.06 ns/op (range 1868.36–2692.21)
ideal: 115.93 ns/op (range 111.33–118.12)
practical estimate (observed Q1): 1909.78 ns/op
Practical / ideal throughput: 6.1%
Current / practical throughput: 98.5%
```

## 059 · Create empty disk B+ trees

Allocate separate metadata and leaf pages, then reopen the empty tree by its physical metadata ID. 63 tests passed.

Create one fanout-three tree. Each call starts with a fresh file fixture and uses the raw pager without WAL sync. The proxy writes precomputed changed pages at known offsets, omitting navigation, allocation, encoding and intermediate writes.

```sh
python3 -m bench.measure 'Create empty disk B+ trees' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
def prepare():
    file.truncate(0)
    return lambda: BPlusTree.create(pages, 3).metadata
def image():
    return os.pread(fd, os.fstat(fd).st_size, 0)
probe = prepare()
old = image()
expected = probe()
new = image()
changed = [(i, new[i:i+4096]) for i in range(0, len(new), 4096)
           if old[i:i+4096] != new[i:i+4096]]
def install():
    for pos, frame in changed:
        os.pwrite(fd, frame, pos)
    return expected
prepare()
assert install() == expected and image() == new
act = prepare()
assert image() == old' 'act()' 'install()' -n 1 -g 16
```

```text
Create empty disk B+ trees
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 16 groups × 1 × 1 ops per trial
current: 33178.81 ns/op (range 31812.62–45593.56)
ideal: 7215.13 ns/op (range 6586.00–9431.88)
practical estimate (observed Q1): 32558.00 ns/op
Practical / ideal throughput: 22.2%
Current / practical throughput: 98.1%
```

## 060 · Seek duplicate keys across linked leaves

Navigate by the smallest key and record ID of each child. Check duplicate-key lookups, misses and inclusive ranges across two leaves. 64 tests passed.

Find both record IDs for key 5 across two leaves under one branch. The proxy extracts the same two IDs from known slots in resident frames, skipping page reads, descent and link checks.

```sh
python3 -m bench.measure 'Seek duplicate keys across linked leaves' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
t = BPlusTree.create(pages, 3)
left, right = pages.allocate(), pages.allocate()
t._save(left, Node(LEAF, [(2, 1), (5, 2)], next=right))
t._save(right, Node(LEAF, [(5, 8), (9, 3)], prev=left))
t._save(t.root, Node(BRANCH, [(2, 1, left), (5, 8, right)]))
layout = ITEM[LEAF]
hits = [(pages.read(left), HEADER.size + layout.size), (pages.read(right), HEADER.size)]
assert list(t.lookup(5)) == [layout.unpack_from(buf, off)[1] for buf, off in hits]' 'list(t.lookup(5))' '[layout.unpack_from(buf, off)[1] for buf, off in hits]' -n 256 -g 1
```

```text
Seek duplicate keys across linked leaves
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 256 × 1 ops per trial
current: 19504.70 ns/op (range 18220.00–20745.16)
ideal: 313.90 ns/op (range 292.90–315.85)
practical estimate (observed Q1): 18839.05 ns/op
Practical / ideal throughput: 1.7%
Current / practical throughput: 96.6%
```

## 061 · Split overflowing B+ tree nodes

Divide a four-entry leaf into two and repair both directions of the link to an existing successor. 65 tests passed.

Split one overfull leaf with a successor at fanout three. Each call starts with a fresh file fixture and uses the raw pager without WAL sync. The proxy writes precomputed changed pages at known offsets, omitting navigation, allocation, encoding and intermediate writes.

```sh
python3 -m bench.measure 'Split overflowing B+ tree nodes' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
def prepare():
    file.truncate(0)
    t = BPlusTree.create(pages, 3)
    successor = t._allocate()
    t._save(successor, Node(LEAF, [(8,0)], prev=t.root))
    leaf = Node(LEAF, [(i,0) for i in range(4)], next=successor)
    return lambda: t._split(t.root, leaf)
def image():
    return os.pread(fd, os.fstat(fd).st_size, 0)
probe = prepare()
old = image()
expected = probe()
new = image()
changed = [(i, new[i:i+4096]) for i in range(0, len(new), 4096)
           if old[i:i+4096] != new[i:i+4096]]
def install():
    for pos, frame in changed:
        os.pwrite(fd, frame, pos)
    return expected
prepare()
assert install() == expected and image() == new
act = prepare()
assert image() == old' 'act()' 'install()' -n 1 -g 16
```

```text
Split overflowing B+ tree nodes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 16 groups × 1 × 1 ops per trial
current: 37691.94 ns/op (range 34011.94–46740.94)
ideal: 6431.76 ns/op (range 6347.88–7892.50)
practical estimate (observed Q1): 37029.44 ns/op
Practical / ideal throughput: 17.4%
Current / practical throughput: 98.2%
```

## 062 · Propagate B+ tree splits to the root

Insert 50 pairs in reverse record order at fanout three, reject a duplicate pair and compare reopened lookups and scans with a sorted reference. 66 tests passed.

Insert the sixteenth ascending pair at fanout three. Each call starts with a fresh file fixture and uses the raw pager without WAL sync. The proxy writes precomputed changed pages at known offsets, omitting navigation, allocation, encoding and intermediate writes.

```sh
python3 -m bench.measure 'Propagate B+ tree splits to the root' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
def prepare():
    file.truncate(0)
    t = BPlusTree.create(pages, 3)
    for i in range(15):
        t.insert(i, i)
    return lambda: t.insert(15, 15)
def image():
    return os.pread(fd, os.fstat(fd).st_size, 0)
probe = prepare()
old = image()
expected = probe()
new = image()
changed = [(i, new[i:i+4096]) for i in range(0, len(new), 4096)
           if old[i:i+4096] != new[i:i+4096]]
def install():
    for pos, frame in changed:
        os.pwrite(fd, frame, pos)
    return expected
prepare()
assert install() == expected and image() == new
act = prepare()
assert image() == old' 'act()' 'install()' -n 1 -g 16
```

```text
Propagate B+ tree splits to the root
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 16 groups × 1 × 1 ops per trial
current: 128020.75 ns/op (range 98589.50–151806.69)
ideal: 15976.56 ns/op (range 13817.75–22029.56)
practical estimate (observed Q1): 115864.87 ns/op
Practical / ideal throughput: 13.8%
Current / practical throughput: 90.5%
```

## 063 · Reuse released B+ tree pages

Store freed node IDs in a persistent chain and verify last-in, first-out reuse after reopen. 67 tests passed.

Allocate one previously released node. Each call starts with a fresh file fixture and uses the raw pager without WAL sync. The proxy writes precomputed changed pages at known offsets, omitting navigation, allocation, encoding and intermediate writes.

```sh
python3 -m bench.measure 'Reuse released B+ tree pages' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
def prepare():
    file.truncate(0)
    t = BPlusTree.create(pages, 3)
    t._release(t._allocate())
    return lambda: t._allocate()
def image():
    return os.pread(fd, os.fstat(fd).st_size, 0)
probe = prepare()
old = image()
expected = probe()
new = image()
changed = [(i, new[i:i+4096]) for i in range(0, len(new), 4096)
           if old[i:i+4096] != new[i:i+4096]]
def install():
    for pos, frame in changed:
        os.pwrite(fd, frame, pos)
    return expected
prepare()
assert install() == expected and image() == new
act = prepare()
assert image() == old' 'act()' 'install()' -n 1 -g 16
```

```text
Reuse released B+ tree pages
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 16 groups × 1 × 1 ops per trial
current: 11081.94 ns/op (range 9357.00–13706.06)
ideal: 4279.62 ns/op (range 3175.31–5464.69)
practical estimate (observed Q1): 10868.81 ns/op
Practical / ideal throughput: 39.4%
Current / practical throughput: 98.1%
```

## 064 · Merge and redistribute short B+ tree nodes

Check both a merge into one leaf and redistribution across two leaves, including the parent separator. 68 tests passed.

Repair a one-entry leaf beside a two-entry sibling at fanout three and save the parent. Each call starts with a fresh file fixture and uses the raw pager without WAL sync. The proxy writes precomputed changed pages at known offsets, omitting navigation, allocation, encoding and intermediate writes.

```sh
python3 -m bench.measure 'Merge and redistribute short B+ tree nodes' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
def prepare():
    file.truncate(0)
    t = BPlusTree.create(pages, 3)
    left, right = t._allocate(), t._allocate()
    t._save(left, Node(LEAF, [(1,0)], next=right))
    t._save(right, Node(LEAF, [(2,0), (3,0)], prev=left))
    parent = Node(BRANCH, [(1,0,left), (2,0,right)])
    t._save(t.root, parent)
    child = t._read(left)
    def repair():
        t._rebalance(parent, 0, child)
        t._save(t.root, parent)
    return lambda: repair()
def image():
    return os.pread(fd, os.fstat(fd).st_size, 0)
probe = prepare()
old = image()
expected = probe()
new = image()
changed = [(i, new[i:i+4096]) for i in range(0, len(new), 4096)
           if old[i:i+4096] != new[i:i+4096]]
def install():
    for pos, frame in changed:
        os.pwrite(fd, frame, pos)
    return expected
prepare()
assert install() == expected and image() == new
act = prepare()
assert image() == old' 'act()' 'install()' -n 1 -g 16
```

```text
Merge and redistribute short B+ tree nodes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 16 groups × 1 × 1 ops per trial
current: 43311.37 ns/op (range 37989.57–53219.43)
ideal: 8708.38 ns/op (range 7304.32–11245.50)
practical estimate (observed Q1): 42207.57 ns/op
Practical / ideal throughput: 20.6%
Current / practical throughput: 97.5%
```

## 065 · Delete B+ tree entries and collapse roots

Remove exact key and record ID pairs, propagate occupancy repairs and reopen a fully emptied tree for reuse. 69 tests passed.

Delete the first pair from a four-entry tree, triggering a leaf merge and root collapse. Each call starts with a fresh file fixture and uses the raw pager without WAL sync. The proxy writes precomputed changed pages at known offsets, omitting navigation, allocation, encoding and intermediate writes.

```sh
python3 -m bench.measure 'Delete B+ tree entries and collapse roots' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
def prepare():
    file.truncate(0)
    t = BPlusTree.create(pages, 3)
    for i in range(4):
        t.insert(i, i)
    return lambda: t.delete(0, 0)
def image():
    return os.pread(fd, os.fstat(fd).st_size, 0)
probe = prepare()
old = image()
expected = probe()
new = image()
changed = [(i, new[i:i+4096]) for i in range(0, len(new), 4096)
           if old[i:i+4096] != new[i:i+4096]]
def install():
    for pos, frame in changed:
        os.pwrite(fd, frame, pos)
    return expected
prepare()
assert install() == expected and image() == new
act = prepare()
assert image() == old' 'act()' 'install()' -n 1 -g 16
```

```text
Delete B+ tree entries and collapse roots
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 16 groups × 1 × 1 ops per trial
current: 58618.94 ns/op (range 45210.44–72951.75)
ideal: 6938.56 ns/op (range 5407.19–7755.44)
practical estimate (observed Q1): 53234.88 ns/op
Practical / ideal throughput: 13.0%
Current / practical throughput: 90.8%
```

## 066 · Verify randomized B+ tree updates

Run 900 seeded insert or delete attempts at fanouts 3, 4 and 5. Check a point lookup and range after every attempt, then validate occupancy, uniform depth, separators and leaf links for each final tree. 70 tests passed.

Materialize an inclusive range from 47 pairs at fanout three with warm file pages. The proxy decodes an already contiguous buffer of qualifying pairs, skipping tree descent, page reads and filtering.

```sh
python3 -m bench.measure 'Verify randomized B+ tree updates' 'from pydb_vm.index.node import Node, HEADER, LEAF, BRANCH, ITEM, MAX_FANOUT
import os
from tempfile import TemporaryFile
from functools import partial
from types import SimpleNamespace
from pydb_vm.index.btree import BPlusTree, META
from pydb_vm.io_layer.pager import allocate_page, read_page, write_page
file = TemporaryFile(dir=".")
fd = file.fileno()
pages = SimpleNamespace(allocate=partial(allocate_page, fd),
    read=partial(read_page, fd), write=partial(write_page, fd))
t = BPlusTree.create(pages, 3)
pairs = [(i%13 - 6, i) for i in range(47)]
for pair in pairs:
    t.insert(*pair)
expected = sorted(p for p in pairs if -1 <= p[0] <= 1)
layout = ITEM[LEAF]
span = b"".join(layout.pack(*p) for p in expected)
assert list(t.scan(-1, 1)) == list(layout.iter_unpack(span))' 'list(t.scan(-1, 1))' 'list(layout.iter_unpack(span))' -n 128 -g 1
```

```text
Verify randomized B+ tree updates
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 128 × 1 ops per trial
current: 69271.33 ns/op (range 64859.33–78298.22)
ideal: 623.50 ns/op (range 600.94–687.20)
practical estimate (observed Q1): 67545.20 ns/op
Practical / ideal throughput: 0.9%
Current / practical throughput: 97.5%
```

## 067 · Tokenize Unicode words and score BM25 terms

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

## 068 · Persist full-text index metadata

Create a term heap and three B+ trees under one metadata page. Verify that a new snapshot reopens the empty index. 73 tests passed.

Reopen the empty index on a warm snapshot of a checkpointed database. The proxy reads only the document count, skipping metadata checks and opening the component trees.

```sh
python3 -m bench.measure 'Persist full-text index metadata' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
db.checkpoint()
from pydb_vm.io_layer.snapshot import Snapshot
data = db.path.open("rb")
wal = db.log.open("rb")
offsets = tempfile.TemporaryFile(dir=folder.name)
snap = Snapshot(data.fileno(), wal.fileno(), offsets.fileno(), db.log.stat().st_size, db.pool)
idx = TextIndex(snap, root)
assert idx.doc_count == META.unpack_from(snap.read(root))[-3]' 'TextIndex(snap, root).doc_count' 'META.unpack_from(snap.read(root))[-3]' -n 128 -g 1
```

```text
Persist full-text index metadata
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 128 × 1 ops per trial
current: 25646.16 ns/op (range 15380.11–29601.59)
ideal: 4781.05 ns/op (range 2746.07–5258.44)
practical estimate (observed Q1): 18448.65 ns/op
Practical / ideal throughput: 25.9%
Current / practical throughput: 71.9%
```

## 069 · Resolve exact terms through a persistent dictionary

Search a hash bucket by key and compare the original UTF-8 bytes. Force a collision between a short word and a 6,000-byte term stored on overflow pages. 74 tests passed.

Find one existing three-byte term on a warm checkpointed snapshot. The proxy compares the same bytes at a known in-memory entry, skipping hashing, tree descent, heap fetch and visibility checks.

```sh
python3 -m bench.measure 'Resolve exact terms through a persistent dictionary' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
    idx._resolve("tea", True)
    idx._save_totals()
db.checkpoint()
from pydb_vm.io_layer.snapshot import Snapshot
data = db.path.open("rb")
wal = db.log.open("rb")
offsets = tempfile.TemporaryFile(dir=folder.name)
snap = Snapshot(data.fileno(), wal.fileno(), offsets.fileno(), db.log.stat().st_size, db.pool)
idx = TextIndex(snap, root)
entry = bytes(4) + b"tea"
assert idx._resolve("tea") == int.from_bytes(entry[:4], "little")' 'idx._resolve("tea")' 'int.from_bytes(entry[:4], "little") if entry[4:] == b"tea" else None' -n 128 -g 1
```

```text
Resolve exact terms through a persistent dictionary
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 128 × 1 ops per trial
current: 22859.13 ns/op (range 19249.49–29548.36)
ideal: 343.70 ns/op (range 231.40–393.83)
practical estimate (observed Q1): 21132.46 ns/op
Practical / ideal throughput: 1.6%
Current / practical throughput: 92.4%
```

## 070 · Index document lengths and term frequencies

Pack a 32-bit term ID, a 64-bit document ID and a 32-bit count into a tree pair. Verify empty input, duplicate ID rejection and the largest unsigned ID. 75 tests passed.

Stage one two-token document in an empty index, excluding commit and WAL sync. Both paths use fresh temporary staging files over a warm snapshot. The proxy installs precomputed page images, skipping tokenization, dictionary lookup, tree traversal and encoding.

```sh
python3 -m bench.measure 'Index document lengths and term frequencies' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
db.checkpoint()
from pydb_vm.io_layer.snapshot import Snapshot
data = db.path.open("rb")
wal = db.log.open("rb")
offsets = tempfile.TemporaryFile(dir=folder.name)
snap = Snapshot(data.fileno(), wal.fileno(), offsets.fileno(), db.log.stat().st_size, db.pool)
idx = TextIndex(snap, root)
from pydb_vm.io_layer.snapshot import Transaction
def transaction():
    stage = tempfile.TemporaryFile(dir=folder.name)
    refs = tempfile.TemporaryFile(dir=folder.name)
    return stage, refs, Transaction(snap, stage.fileno(), refs.fileno())
s1, r1, probe = transaction()
TextIndex(probe, root).add(7, "tea Tea")
images = list(probe.images())
def install(tx):
    while tx.page_count < probe.page_count:
        tx.allocate()
    for page, frame in images:
        tx.write(page, frame)
s2, r2, test = transaction()
install(test)
assert sorted(test.images()) == sorted(images)
s3, r3, tx = transaction()
writer = TextIndex(tx, root)' 'writer.add(7, "tea Tea")' 'install(tx)' -n 1 -g 6
```

```text
Index document lengths and term frequencies
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 6 groups × 1 × 1 ops per trial
current: 278782.01 ns/op (range 247167.00–409712.68)
ideal: 67872.16 ns/op (range 53776.84–103554.83)
practical estimate (observed Q1): 259717.33 ns/op
Practical / ideal throughput: 26.1%
Current / practical throughput: 93.2%
```

## 071 · Stream postings in document ID order

Decode postings for document IDs below and above the signed 64-bit maximum. Check repeated words, missing terms and rejection of multiword inputs. 76 tests passed.

Fetch two postings from three checkpointed documents with warm frames. The proxy decodes the low halves of two known in-memory entries and omits tokenization, term resolution, tree reads and high document-ID bits, which are zero here.

```sh
python3 -m bench.measure 'Stream postings in document ID order' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
    for pair in docs:
        idx.add(*pair)
db.checkpoint()
from pydb_vm.io_layer.snapshot import Snapshot
data = db.path.open("rb")
wal = db.log.open("rb")
offsets = tempfile.TemporaryFile(dir=folder.name)
snap = Snapshot(data.fileno(), wal.fileno(), offsets.fileno(), db.log.stat().st_size, db.pool)
idx = TextIndex(snap, root)
entries = [(3 << 32) | 2, (5 << 32) | 1]
assert list(idx.postings("Tea")) == [(v >> 32, v & 0xffffffff) for v in entries]' 'list(idx.postings("Tea"))' '[(v >> 32, v & 0xffffffff) for v in entries]' -n 128 -g 1
```

```text
Stream postings in document ID order
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 128 × 1 ops per trial
current: 58952.02 ns/op (range 43861.81–61952.84)
ideal: 665.81 ns/op (range 383.29–747.05)
practical estimate (observed Q1): 58419.65 ns/op
Practical / ideal throughput: 1.1%
Current / practical throughput: 99.1%
```

## 072 · Rank top K documents with BM25

Merge postings by document ID, account for repeated query terms and break ties by smaller ID. Check the top two hits against hand-computed scores on three documents. 77 tests passed.

Return the top two hits among three matches on a warm checkpointed snapshot. The proxy scores and sorts three known frequency vectors with precomputed IDF and lengths. It skips tokenization, page fetches, document-frequency scans and posting merges. The engine bounds the result heap by K and also keeps one stream per distinct query term.

```sh
python3 -m bench.measure 'Rank top K documents with BM25' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
    for pair in docs:
        idx.add(*pair)
db.checkpoint()
from pydb_vm.io_layer.snapshot import Snapshot
data = db.path.open("rb")
wal = db.log.open("rb")
offsets = tempfile.TemporaryFile(dir=folder.name)
snap = Snapshot(data.fileno(), wal.fileno(), offsets.fileno(), db.log.stat().st_size, db.pool)
idx = TextIndex(snap, root)
from pydb_vm.index.bm25 import bm25, inverse_frequency
idf = inverse_frequency(3, 2)
freqs = [(3, [2]), (5, [1, 1]), (9, [1])]
def reference():
    scores = [(d, sum(bm25(f, 2, 2, idf) for f in fs)) for d, fs in freqs]
    return sorted(scores, key=lambda hit: (-hit[1], hit[0]))[:2]
assert idx.rank("tea coffee", 2) == reference()' 'idx.rank("tea coffee", 2)' 'reference()' -n 64 -g 1
```

```text
Rank top K documents with BM25
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 64 × 1 ops per trial
current: 170673.58 ns/op (range 153975.11–230859.48)
ideal: 3005.83 ns/op (range 2710.81–3264.08)
practical estimate (observed Q1): 163122.84 ns/op
Practical / ideal throughput: 1.8%
Current / practical throughput: 95.6%
```

## 073 · Publish text documents in checkpointed batches

Stream documents into transactions and checkpoint each completed batch. Verify that a failing batch rolls back while earlier batches remain visible. 78 tests passed.

Index three tiny documents in batches of two and one, including WAL sync and both checkpoints. The proxy installs and syncs the two known final files once, omitting index construction, locks, intermediate WAL images and atomic replacement. Sync variance can dominate these tiny batches.

```sh
python3 -m bench.measure 'Publish text documents in checkpointed batches' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
db.checkpoint()
import os
from shutil import copyfile
from pydb_vm.index.ingest import ingest
def clone(name):
    copy = Database(path / name)
    copyfile(db.path, copy.path)
    copyfile(db.log, copy.log)
    return copy
probe = clone("probe")
assert ingest(probe, root, iter(docs), 2) == 3
frames, anchor = probe.path.read_bytes(), probe.log.read_bytes()
def install(target):
    for file, image in [(target.path, frames), (target.log, anchor)]:
        with file.open("r+b", buffering=0) as dest:
            dest.write(image)
            os.fsync(dest)
    return 3
test = clone("test")
assert install(test) == 3 and test.path.read_bytes() == frames and test.log.read_bytes() == anchor
fresh = clone("fresh")' 'ingest(fresh, root, iter(docs), 2)' 'install(fresh)' -n 1 -g 3
```

```text
Publish text documents in checkpointed batches
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 3 groups × 1 × 1 ops per trial
current: 7724530.00 ns/op (range 7505797.99–8945614.99)
ideal: 1259491.66 ns/op (range 1204673.33–2962572.34)
practical estimate (observed Q1): 7634811.67 ns/op
Practical / ideal throughput: 16.5%
Current / practical throughput: 98.8%
```

## 074 · Create and query text indexes from the CLI

Create an index, ingest a JSON line and query by metadata ID across three separate processes. 79 tests passed.

Start a fresh CLI process, rank three checkpointed documents and capture two JSON hits. Files are warm in the Linux page cache. The proxy also launches a subprocess and transfers the same output bytes, using cat to omit Python startup, database access, ranking and JSON encoding.

```sh
python3 -m bench.measure 'Create and query text indexes from the CLI' 'import tempfile
from pathlib import Path
from pydb_vm.database import Database
from pydb_vm.index.text import TextIndex, META
folder = tempfile.TemporaryDirectory(dir=".")
path = Path(folder.name)
db = Database(path / "docs")
docs = [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]
with db.transaction() as tx:
    idx = TextIndex.create(tx)
    root = idx.metadata
    for pair in docs:
        idx.add(*pair)
db.checkpoint()
from pydb_vm.io_layer.snapshot import Snapshot
data = db.path.open("rb")
wal = db.log.open("rb")
offsets = tempfile.TemporaryFile(dir=folder.name)
snap = Snapshot(data.fileno(), wal.fileno(), offsets.fileno(), db.log.stat().st_size, db.pool)
idx = TextIndex(snap, root)
import json, subprocess, sys
expected = path / "expected"
expected.write_text(json.dumps(idx.rank("tea coffee", 2)) + "\n")
args = [sys.executable, "-m", "pydb_vm.text_cli", "query", str(db.path), str(root), "tea coffee", "--limit", "2"]
assert subprocess.check_output(args) == expected.read_bytes()' 'subprocess.check_output(args)' 'subprocess.check_output(["cat", expected])' -n 1 -g 2
```

```text
Create and query text indexes from the CLI
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 2 groups × 1 × 1 ops per trial
current: 79123884.00 ns/op (range 72530797.49–87176934.50)
ideal: 3229340.49 ns/op (range 2733863.00–3916845.51)
practical estimate (observed Q1): 76439877.00 ns/op
Practical / ideal throughput: 4.2%
Current / practical throughput: 96.6%
```

## 075 · Tokenize SQL identifiers and literals

Normalize unquoted names and preserve quoted text, escaped quotes and signed numbers. Reject unknown tokens at their character offsets. 80 tests passed.

The warm regex matches the same string without checking token boundaries, skipping whitespace or normalizing identifiers.

```sh
python3 -m bench.measure 'Tokenize SQL identifiers and literals' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = "SELECT X, Y FROM Logs WHERE ts >= -.3E+2 AND msg <> '"'"'IT'"'"''"'"'s OK'"'"';"' 'lex(sql)' '_TOKEN.findall(sql)' -n 1000 -g 1
```

```text
Tokenize SQL identifiers and literals
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 13151.10 ns/op (range 12848.39–15493.60)
ideal: 5629.25 ns/op (range 5443.02–6361.02)
practical estimate (observed Q1): 12909.69 ns/op
Practical / ideal throughput: 43.6%
Current / practical throughput: 98.2%
```

## 076 · Read comma separated SQL names

Recognize an identifier list with a one-token lookahead and reject reserved words as names. 81 tests passed.

Lexing the same warm string skips identifier checks, list parsing and tuple allocation.

```sh
python3 -m bench.measure 'Read comma separated SQL names' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = '"'"'ts, price, message'"'"'; from pydb_vm.sql.parser import _Parser' 'stream = _Parser(sql); stream.listed(stream.name)' 'lex(sql)' -n 1000 -g 1
```

```text
Read comma separated SQL names
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 5629.53 ns/op (range 5443.34–5840.10)
ideal: 3833.29 ns/op (range 3580.17–3963.16)
practical estimate (observed Q1): 5582.37 ns/op
Practical / ideal throughput: 68.7%
Current / practical throughput: 99.2%
```

## 077 · Parse CREATE TABLE schemas

Build an immutable schema from a single CREATE TABLE statement. Normalize numeric type aliases and reject duplicate columns, invalid types and trailing commands. 82 tests passed.

Lexing the same warm SQL string skips grammar checks, literal conversion and abstract syntax tree construction.

```sh
python3 -m bench.measure 'Parse CREATE TABLE schemas' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = '"'"'CREATE TABLE Logs (ts integer, ms REAL, msg text);'"'"'; from pydb_vm.sql.parser import parse' 'parse(sql)' 'lex(sql)' -n 1000 -g 1
```

```text
Parse CREATE TABLE schemas
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 17711.07 ns/op (range 16527.51–18935.46)
ideal: 12278.18 ns/op (range 11837.75–12515.02)
practical estimate (observed Q1): 16807.24 ns/op
Practical / ideal throughput: 73.1%
Current / practical throughput: 94.9%
```

## 078 · Parse INSERT rows with typed literals

Decode one VALUES tuple, including signed integers, finite floating-point numbers and doubled apostrophes. Reject expressions, missing values and floating-point overflow. 83 tests passed.

Lexing the same warm SQL string skips grammar checks, literal conversion and abstract syntax tree construction.

```sh
python3 -m bench.measure 'Parse INSERT rows with typed literals' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = "INSERT INTO Logs VALUES (-1, .2e2, '"'"'It'"'"''"'"'s OK'"'"', '"'"''"'"');"; from pydb_vm.sql.parser import parse' 'parse(sql)' 'lex(sql)' -n 1000 -g 1
```

```text
Parse INSERT rows with typed literals
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 17773.26 ns/op (range 17302.79–20778.27)
ideal: 12460.59 ns/op (range 11881.17–13562.88)
practical estimate (observed Q1): 17566.34 ns/op
Practical / ideal throughput: 70.9%
Current / practical throughput: 98.8%
```

## 079 · Parse SELECT projections and EXPLAIN

Support wildcard and qualified projections. Preserve the EXPLAIN flag in a frozen query object and reject incomplete statements. 84 tests passed.

Lexing the same warm SQL string skips grammar checks, literal conversion and abstract syntax tree construction.

```sh
python3 -m bench.measure 'Parse SELECT projections and EXPLAIN' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = '"'"'EXPLAIN SELECT logs.ts, msg FROM Logs;'"'"'; from pydb_vm.sql.parser import parse' 'parse(sql)' 'lex(sql)' -n 1000 -g 1
```

```text
Parse SELECT projections and EXPLAIN
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 11296.23 ns/op (range 11143.74–21385.78)
ideal: 7202.79 ns/op (range 6947.34–12932.59)
practical estimate (observed Q1): 11217.16 ns/op
Practical / ideal throughput: 64.2%
Current / practical throughput: 99.3%
```

## 080 · Parse comparisons and MATCH predicates

Separate the AND in an inclusive BETWEEN from conjunctions. Preserve predicate order and normalize both SQL spellings for inequality. 85 tests passed.

Lexing the same warm SQL string skips grammar checks, literal conversion and abstract syntax tree construction.

```sh
python3 -m bench.measure 'Parse comparisons and MATCH predicates' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = "SELECT ts FROM logs WHERE ts BETWEEN 3 AND 9 AND ms <> .5 AND MATCH(msg, '"'"'Core Dump'"'"')"; from pydb_vm.sql.parser import parse' 'parse(sql)' 'lex(sql)' -n 1000 -g 1
```

```text
Parse comparisons and MATCH predicates
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 31538.28 ns/op (range 30389.12–32146.73)
ideal: 19577.98 ns/op (range 18352.84–21205.88)
practical estimate (observed Q1): 30999.33 ns/op
Practical / ideal throughput: 63.2%
Current / practical throughput: 98.3%
```

## 081 · Parse joins and ordered result limits

Represent a two-table equijoin, one optional sort key and a nonnegative integer limit. Test clause order and a ranked join with qualified names. 86 tests passed.

Lexing the same warm SQL string skips grammar checks, literal conversion and abstract syntax tree construction.

```sh
python3 -m bench.measure 'Parse joins and ordered result limits' 'from pydb_vm.sql.lexer import lex, _TOKEN; sql = "EXPLAIN SELECT a.id, b.msg FROM a JOIN b ON a.id = b.id WHERE MATCH(b.msg, '"'"'error'"'"') ORDER BY score DESC LIMIT 10"; from pydb_vm.sql.parser import parse' 'parse(sql)' 'lex(sql)' -n 1000 -g 1
```

```text
Parse joins and ordered result limits
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 42314.49 ns/op (range 41020.40–43361.79)
ideal: 29867.31 ns/op (range 28248.10–46090.15)
practical estimate (observed Q1): 42128.66 ns/op
Practical / ideal throughput: 70.9%
Current / practical throughput: 99.6%
```

## 082 · Encode typed SQL values

Enforce arity, signed 64-bit integers, finite doubles and length-prefixed UTF-8 text. Check the exact bytes of a mixed row. 87 tests passed.

Encode one warm 25-byte mixed row. The proxy packs a known layout with pre-encoded text and skips validation and UTF-8 conversion.

```sh
python3 -m bench.measure 'Encode typed SQL values' 'import struct; from pydb_vm.sql.row import encode; cols=(("ts","int"),("cost","float"),("body","text")); values=(-24,0.125,"café")' 'encode(cols,values)' 'struct.pack("<qdI5s",-24,0.125,5,b"caf\xc3\xa9")' -n 1000 -g 1
```

```text
Encode typed SQL values
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1349.94 ns/op (range 1329.96–1399.74)
ideal: 139.40 ns/op (range 125.03–150.16)
practical estimate (observed Q1): 1345.64 ns/op
Practical / ideal throughput: 10.4%
Current / practical throughput: 99.7%
```

## 083 · Decode rows against SQL column types

Round-trip mixed values including a signed boundary. Reject every truncation, invalid UTF-8, trailing bytes and NaN. 88 tests passed.

Decode a warm 25-byte row. The proxy unpacks the fixed layout and skips schema dispatch, text conversion and field checks.

```sh
python3 -m bench.measure 'Decode rows against SQL column types' 'import struct; from pydb_vm.sql.row import encode; cols=(("ts","int"),("cost","float"),("body","text")); values=(-24,0.125,"café"); from pydb_vm.sql.row import decode; raw=encode(cols,values)' 'decode(cols,raw)' 'struct.unpack("<qdI5s",raw)' -n 1000 -g 1
```

```text
Decode rows against SQL column types
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 2153.03 ns/op (range 1213.65–2285.42)
ideal: 210.24 ns/op (range 113.25–235.08)
practical estimate (observed Q1): 1268.14 ns/op
Practical / ideal throughput: 16.6%
Current / practical throughput: 58.9%
```

## 084 · Validate SQL catalog entries

Reject empty or duplicate columns, unsupported types, invalid identifiers and unrelated heaps without the SQL signature. 89 tests passed.

Validate a table name and three warm columns. The proxy counts distinct names and skips identifier and type checks.

```sh
python3 -m bench.measure 'Validate SQL catalog entries' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import _validate' '_validate("logs",cols)' 'len(set(c for c,_ in cols))' -n 1000 -g 1
```

```text
Validate SQL catalog entries
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1418.72 ns/op (range 1408.37–1479.48)
ideal: 404.82 ns/op (range 392.73–416.52)
practical estimate (observed Q1): 1415.19 ns/op
Practical / ideal throughput: 28.6%
Current / practical throughput: 99.8%
```

## 085 · Create and reopen indexed SQL tables

Reserve heap root zero for versioned catalog entries. Reopen two distinct schemas after checkpoint and check automatic integer and text index roots. 90 tests passed.

Open the sole three-column table in a warm snapshot with eight frames. The proxy decodes the known metadata record and skips catalog navigation, validation and handle construction.

```sh
python3 -m bench.measure 'Create and reopen indexed SQL tables' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs"); import json; from pydb_vm.io_layer.table import Heap; raw=list(Heap(view,0).scan())[1][1]' 'Table.open(view,"logs")' 'json.loads(raw)' -n 200 -g 1
```

```text
Create and reopen indexed SQL tables
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 200 × 1 ops per trial
current: 31459.09 ns/op (range 30147.68–46102.34)
ideal: 3379.12 ns/op (range 3290.08–6365.47)
practical estimate (observed Q1): 30786.25 ns/op
Practical / ideal throughput: 11.0%
Current / practical throughput: 97.9%
```

## 086 · Insert typed records and update all column indexes

Pack page and slot into one row ID. Compare reopened scans and direct fetches against inline and 15,000-byte overflow rows. 91 tests passed.

Fetch the first of 32 indexed records in a warm snapshot. The proxy decodes its known bytes and omits the page lookup and visibility check.

```sh
python3 -m bench.measure 'Insert typed records and update all column indexes' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs"); rid=next(table.scan())[0]; raw=table.heap.get(divmod(rid,1<<16)); from pydb_vm.sql.row import decode' 'table.get(rid)' 'decode(cols,raw)' -n 500 -g 1
```

```text
Insert typed records and update all column indexes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 500 × 1 ops per trial
current: 6905.80 ns/op (range 6647.12–11668.24)
ideal: 1158.61 ns/op (range 1085.98–2023.95)
practical estimate (observed Q1): 6747.99 ns/op
Practical / ideal throughput: 17.2%
Current / practical throughput: 97.7%
```

## 087 · Expose integer range and ranked text cursors

Retrieve duplicates by integer key. Compare a tied top-one result to all hits and reject incorrect column types. 92 tests passed.

Retrieve four of 32 rows through an integer range with a warm eight-frame pool. The proxy fetches rows by the four known identifiers and skips index traversal.

```sh
python3 -m bench.measure 'Expose integer range and ranked text cursors' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs"); rids=[rid for rid,row in table.scan() if 4<=row[0]<=7]' 'list(table.range("ts",4,7))' '[(rid,table.get(rid)) for rid in rids]' -n 100 -g 1
```

```text
Expose integer range and ranked text cursors
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 100 × 1 ops per trial
current: 52745.19 ns/op (range 52106.14–81394.60)
ideal: 30087.92 ns/op (range 28185.66–47077.50)
practical estimate (observed Q1): 52427.78 ns/op
Practical / ideal throughput: 57.4%
Current / practical throughput: 99.4%
```

## 088 · Verify SQL index rollback and snapshot isolation

Inject a text write failure after heap and integer changes. Check atomic rollback and compare both indexes across two snapshots spanning a committed insert. 94 tests passed.

Rank two of four matches in a 32-row snapshot with an eight-frame pool. The proxy selects from known scores and skips metadata, dictionary, postings and length lookups plus BM25 scoring. The tests exercise rollback separately.

```sh
python3 -m bench.measure 'Verify SQL index rollback and snapshot isolation' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs"); import heapq; scores=list(table.scores("body","alert"))' 'table.rank("body","alert",2)' 'heapq.nsmallest(2, scores, key=lambda hit: (-hit[1], hit[0]))' -n 50 -g 1
```

```text
Verify SQL index rollback and snapshot isolation
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 50 × 1 ops per trial
current: 206127.24 ns/op (range 198192.82–295452.74)
ideal: 1952.32 ns/op (range 1819.92–3793.42)
practical estimate (observed Q1): 203722.06 ns/op
Practical / ideal throughput: 1.0%
Current / practical throughput: 98.8%
```

## 089 · Score full scans independently of text indexes

Tokenize heap rows in one pass and spool term counts for hits. Compare scores, repeated words, missing terms and ties with the ranked cursor. 95 tests passed.

Scan 32 warm records with four matches and keep three. The proxy decodes every row but skips tokenization, temporary file I/O, scoring and selection.

```sh
python3 -m bench.measure 'Score full scans independently of text indexes' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs"); import heapq; scores=list(table.scores("body","alert")); from bench.reference import reference' 'reference(table, "body", "alert", 3)' 'sum(1 for _ in table.scan())' -n 100 -g 1
```

```text
Score full scans independently of text indexes
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 100 × 1 ops per trial
current: 365260.99 ns/op (range 352807.30–478886.95)
ideal: 132271.67 ns/op (range 126123.93–145425.67)
practical estimate (observed Q1): 361177.80 ns/op
Practical / ideal throughput: 36.6%
Current / practical throughput: 98.9%
```

## 090 · Dispatch register bytecode over a row cursor

Open a cursor, advance to EOF and copy one column per row into a scalar result register. Reject unknown instructions. 96 tests passed.

Project 32 memory-resident rows. The list comprehension skips cursor enumeration, dispatch, register storage and generator yields.

```sh
python3 -m bench.measure 'Dispatch register bytecode over a row cursor' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
code=[("OPEN_CURSOR",0,"logs"),("NEXT",0,1),("COLUMN",2,1,0),("YIELD_ROW",2),("JUMP",1)]' 'list(run(code,tables))' '[(row[0],) for row in rows]' -n 128 -g 1
```

```text
Dispatch register bytecode over a row cursor
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 128 × 1 ops per trial
current: 52211.00 ns/op (range 49397.42–54665.18)
ideal: 1349.11 ns/op (range 1270.47–1862.69)
practical estimate (observed Q1): 51565.66 ns/op
Practical / ideal throughput: 2.6%
Current / practical throughput: 98.8%
```

## 091 · Apply predicates and limits to lazy cursors

Filter a range and inequality together, including a zero-row limit. 97 tests passed.

Return two matches from 32 in-memory rows. Direct slicing knows the two qualifying positions and skips comparison and VM overhead.

```sh
python3 -m bench.measure 'Apply predicates and limits to lazy cursors' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
code=[("OPEN_CURSOR",0,"logs"),("EVAL_PRED",0,0,"between",12,24),("LIMIT",0,2),("NEXT",0,1),("COLUMN",2,1,0),("YIELD_ROW",2),("JUMP",3)]' 'list(run(code,tables))' '[(row[0],) for row in rows[12:14]]' -n 256 -g 1
```

```text
Apply predicates and limits to lazy cursors
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 256 × 1 ops per trial
current: 9791.24 ns/op (range 9444.17–10258.27)
ideal: 198.56 ns/op (range 191.87–207.25)
practical estimate (observed Q1): 9506.14 ns/op
Practical / ideal throughput: 2.1%
Current / practical throughput: 97.1%
```

## 092 · Open range and BM25 cursors in the VM

Drive an inclusive index range or append the BM25 score to a fetched row. Test score projection. 98 tests passed.

Project four timestamps from 32 rows on a warm snapshot. The proxy fetches the same records by known IDs and skips the seek and dispatch.

```sh
python3 -m bench.measure 'Open range and BM25 cursors in the VM' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
code=[("SEEK_GE",0,"logs","ts",4,7),("NEXT",0,1),("COLUMN",2,1,0),("YIELD_ROW",2),("JUMP",1)]
rids=[rid for rid,row in table.range("ts",4,7)]' 'list(run(code,tables))' '[(table.get(rid)[0],) for rid in rids]' -n 60 -g 1
```

```text
Open range and BM25 cursors in the VM
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 60 × 1 ops per trial
current: 69497.55 ns/op (range 63956.55–81768.82)
ideal: 29044.03 ns/op (range 27926.02–37644.87)
practical estimate (observed Q1): 67743.70 ns/op
Practical / ideal throughput: 42.9%
Current / practical throughput: 97.5%
```

## 093 · Join rows with index probes and nested loops

Preserve duplicate keys in an integer join and apply inner predicates before combining text-key matches. 99 tests passed.

Probe four integer keys against 32 rows on a warm view. The proxy fetches the known matching row IDs and skips probes and comparisons.

```sh
python3 -m bench.measure 'Join rows with index probes and nested loops' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.vm.machine import joined
left=[(i,) for i in range(4)]
rids=[rid for rid,row in table.range("ts",0,3)]' 'list(joined(left,0,table,0,()))' '[row+table.get(rid) for row,rid in zip(left,rids)]' -n 25 -g 1
```

```text
Join rows with index probes and nested loops
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 25 × 1 ops per trial
current: 126051.28 ns/op (range 120009.68–153687.72)
ideal: 31765.80 ns/op (range 29719.28–51263.28)
practical estimate (observed Q1): 122761.80 ns/op
Practical / ideal throughput: 25.9%
Current / practical throughput: 97.4%
```

## 094 · Bind SQL names and check predicate types

Reject ambiguous columns and invalid endpoints before execution. Resolve a qualified right-hand join key. 100 tests passed.

Resolve one qualified reference among three warm columns. An offset lookup skips name matching and ambiguity detection.

```sh
python3 -m bench.measure 'Bind SQL names and check predicate types' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
from pydb_vm.sql.compiler import Schema
schema=Schema(tables,"logs")' 'schema.resolve("logs.body")' 'schema.columns[2][1]' -n 1000 -g 1
```

```text
Bind SQL names and check predicate types
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 639.12 ns/op (range 633.99–660.51)
ideal: 23.60 ns/op (range 23.30–24.43)
practical estimate (observed Q1): 636.28 ns/op
Practical / ideal throughput: 3.7%
Current / practical throughput: 99.6%
```

## 095 · Choose integer seek bounds and retain residual filters

Translate strict integer comparisons into inclusive bounds, preserve other predicates and fall back to a scan for fractional bounds. 101 tests passed.

Plan two prebound predicates. The proxy slices the known range and residual without checking types or choosing a cursor.

```sh
python3 -m bench.measure 'Choose integer seek bounds and retain residual filters' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
from pydb_vm.sql.compiler import Schema,access
schema=Schema(tables,"logs")
predicates=[(1,">",0.0,None),(0,"between",4,8)]' 'access("logs",schema,predicates)' 'predicates[1][2:],predicates[:1]' -n 1000 -g 1
```

```text
Choose integer seek bounds and retain residual filters
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 1170.48 ns/op (range 1128.55–1668.82)
ideal: 111.08 ns/op (range 105.32–205.77)
practical estimate (observed Q1): 1136.86 ns/op
Practical / ideal throughput: 9.8%
Current / practical throughput: 97.1%
```

## 096 · Merge sorted SQL runs with stable ties

Round-trip flat SQL tuples through UTF-8 JSON lines. Preserve duplicate-key order, a signed integer boundary, Unicode and embedded newlines in descending output. 102 tests passed.

Merge two warm 32-row files. The proxy sorts the original in-memory tuples using the same key and skips opening, reading and decoding both runs.

```sh
python3 -m bench.measure 'Merge sorted SQL runs with stable ties' 'from pydb_vm.vm import sort; from operator import itemgetter; key=itemgetter(0); import tempfile; from pathlib import Path; d=tempfile.TemporaryDirectory(dir="."); root=Path(d.name); rows=[(i%32,i) for i in range(64)]; paths=[root/"a",root/"b"]; sort._write(paths[0],rows[:32]); sort._write(paths[1],rows[32:])' 'list(sort._merge(paths,key,False))' 'sorted(rows,key=key)' -n 30 -g 1
```

```text
Merge sorted SQL runs with stable ties
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 30 × 1 ops per trial
current: 188313.93 ns/op (range 165317.63–210908.63)
ideal: 1731.23 ns/op (range 1559.93–2932.17)
practical estimate (observed Q1): 178379.77 ns/op
Practical / ideal throughput: 1.0%
Current / practical throughput: 94.7%
```

## 097 · Cap external merge fan-in at eight files

Merge 65 singleton runs through two consolidation passes and a final stream. Compare stable ascending and descending results and check the remaining file count. 103 tests passed.

Merge nine runs of eight records each. The in-memory stable sort omits temporary file I/O, JSON conversions and consolidation. Each group recreates the inputs outside the clock.

```sh
python3 -m bench.measure 'Cap external merge fan-in at eight files' 'from pydb_vm.vm import sort; from operator import itemgetter; key=itemgetter(0); import tempfile; from pathlib import Path; d=tempfile.TemporaryDirectory(dir="."); root=Path(d.name); rows=[(i%8,i) for i in range(72)]
for i in range(9):
    sort._write(root / str(i),rows[i*8:i*8+8])' 'list(sort._passes(root,9,key,False))' 'sorted(rows,key=key)' -n 1 -g 4
```

```text
Cap external merge fan-in at eight files
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 4 groups × 1 × 1 ops per trial
current: 1654251.50 ns/op (range 1509066.00–1779038.74)
ideal: 10242.25 ns/op (range 8500.00–12759.00)
practical estimate (observed Q1): 1610614.75 ns/op
Practical / ideal throughput: 0.6%
Current / practical throughput: 97.4%
```

## 098 · Spill large sorts to temporary runs

Estimate row memory while reading a single-pass source. Force 25 runs, verify stable output and check scratch cleanup after both early and normal exit. 104 tests passed.

Order 65 records with 64 KiB text fields in two runs. The proxy sorts the input tuples in RAM and copies each text field through UTF-8, skipping size accounting, JSON framing, file I/O and the final merge. The 4 MiB threshold estimates row sizes, not total process memory.

```sh
python3 -m bench.measure 'Spill large sorts to temporary runs' 'from pydb_vm.vm import sort; from operator import itemgetter; key=itemgetter(0); rows=[(i%4,i,"z"*65536) for i in range(65)]' 'list(sort._external(iter(rows),key,False,"."))' '[(k,i,s.encode().decode()) for k,i,s in sorted(rows,key=key)]' -n 1 -g 1
```

```text
Spill large sorts to temporary runs
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1 × 1 ops per trial
current: 32523730.01 ns/op (range 32193664.99–33127906.00)
ideal: 802656.98 ns/op (range 698194.00–1550983.00)
practical estimate (observed Q1): 32374609.00 ns/op
Practical / ideal throughput: 2.5%
Current / practical throughput: 99.5%
```

## 099 · Use bounded heaps for small ordered limits

Compare stable top-K and external ordering to a reference sort across limits from zero to beyond platform size. Verify early cleanup for a spilled LIMIT query. 105 tests passed.

Select ten descending rows with ties from 256 warm pairs. The proxy gathers the known ten winners by position, omitting the scan, comparisons, tie handling and heap operations.

```sh
python3 -m bench.measure 'Use bounded heaps for small ordered limits' 'from pydb_vm.vm import sort; from operator import itemgetter; key=itemgetter(0); rows=[(i*13%41,i) for i in range(256)]; winners=sorted(rows,key=key,reverse=True)[:10]' 'list(sort.ordered(iter(rows),0,True,10))' '[rows[i] for _,i in winners]' -n 250 -g 1
```

```text
Use bounded heaps for small ordered limits
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 250 × 1 ops per trial
current: 22439.06 ns/op (range 21587.80–25789.82)
ideal: 350.07 ns/op (range 309.58–700.84)
practical estimate (observed Q1): 22086.93 ns/op
Practical / ideal throughput: 1.6%
Current / practical throughput: 98.4%
```

## 100 · Execute ordered limits in the bytecode loop

Connect a sort cursor to the VM and project the two largest values in order. 106 tests passed.

Read the largest two values of 32 in-memory rows. The proxy exploits the known ascending order to omit heap selection and dispatch.

```sh
python3 -m bench.measure 'Execute ordered limits in the bytecode loop' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
code=[("OPEN_CURSOR",0,"logs"),("ORDER_BY",0,0,True,2),("NEXT",0,1),("COLUMN",2,1,0),("YIELD_ROW",2),("JUMP",2)]' 'list(run(code,tables))' '[(row[0],) for row in rows[:-3:-1]]' -n 300 -g 1
```

```text
Execute ordered limits in the bytecode loop
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 300 × 1 ops per trial
current: 13622.36 ns/op (range 13343.07–14268.06)
ideal: 225.33 ns/op (range 222.88–283.60)
practical estimate (observed Q1): 13543.51 ns/op
Practical / ideal throughput: 1.7%
Current / practical throughput: 99.4%
```

## 101 · Compile projections and range queries to register bytecode

Compare an optimized seek with a forced scan under a residual filter, descending order and LIMIT. 107 tests passed.

Compile a parsed two-column SELECT over three columns. Copying a precompiled instruction sequence skips binding, planning and instruction construction.

```sh
python3 -m bench.measure 'Compile projections and range queries to register bytecode' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
from pydb_vm.sql.parser import parse
from pydb_vm.sql.compiler import compile_select
q=parse("select ts, cost from logs where ts between 5 and 12 and cost > 4 order by ts desc limit 2")
code=compile_select(q,tables)' 'compile_select(q,tables)' 'code.copy()' -n 500 -g 1
```

```text
Compile projections and range queries to register bytecode
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 500 × 1 ops per trial
current: 7410.73 ns/op (range 7327.57–7715.73)
ideal: 56.40 ns/op (range 55.69–61.40)
practical estimate (observed Q1): 7360.52 ns/op
Practical / ideal throughput: 0.8%
Current / practical throughput: 99.3%
```

## 102 · Push safe top K limits into ranked searches

Rank by score by default. Keep all candidate hits when an additional filter would invalidate early truncation. 108 tests passed.

Compile a parsed top-two MATCH. The prebuilt program copy skips name and type checks and limit pushdown.

```sh
python3 -m bench.measure 'Push safe top K limits into ranked searches' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
from pydb_vm.sql.parser import parse
from pydb_vm.sql.compiler import compile_select
q=parse("select ts, score from logs where match(body,'"'"'red'"'"') order by score desc limit 2")
code=compile_select(q,tables)' 'compile_select(q,tables)' 'code.copy()' -n 1000 -g 1
```

```text
Push safe top K limits into ranked searches
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 1000 × 1 ops per trial
current: 6748.43 ns/op (range 6231.68–7044.64)
ideal: 64.16 ns/op (range 60.11–64.99)
practical estimate (observed Q1): 6654.91 ns/op
Practical / ideal throughput: 1.0%
Current / practical throughput: 98.6%
```

## 103 · Push filters into both sides of a join

Bind columns by table, handle reversed key order and prove that a rejected outer row causes no inner lookup. 109 tests passed.

Compile one pre-parsed join with two filters. The proxy copies an existing instruction list and skips binding, join selection and predicate partitioning.

```sh
python3 -m bench.measure 'Push filters into both sides of a join' 'from pydb_vm.vm.machine import run
from types import SimpleNamespace
rows=[(i, i/2, "red" if i%8==0 else "blue") for i in range(32)]
table=SimpleNamespace(columns=(("ts","int"),("cost","float"),("body","text")),scan=lambda:enumerate(rows))
tables={"logs":table}
from pydb_vm.sql.parser import parse
from pydb_vm.sql.compiler import compile_select
tables["meta"]=SimpleNamespace(columns=(("ts","int"),("n","int")))
q=parse("select logs.ts,n from logs join meta on meta.ts=logs.ts where cost > 2 and n > 1")
code=compile_select(q,tables)' 'compile_select(q,tables)' 'code.copy()' -n 500 -g 1
```

```text
Push filters into both sides of a join
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 500 × 1 ops per trial
current: 11551.17 ns/op (range 11329.28–12284.35)
ideal: 60.78 ns/op (range 58.27–89.00)
practical estimate (observed Q1): 11509.33 ns/op
Practical / ideal throughput: 0.5%
Current / practical throughput: 99.6%
```

## 104 · Execute SQL and explain the exact instruction stream

Create and populate typed tables, reopen from disk and run both integer and ranked queries. Return PC-numbered bytecode for EXPLAIN. 110 tests passed.

Execute the complete SELECT over 32 checkpointed rows with an eight-frame pool. The proxy reuses a warm open snapshot and directly projects four index hits, skipping SQL, new locks and VM dispatch.

```sh
python3 -m bench.measure 'Execute SQL and explain the exact instruction stream' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.sql.engine import execute
context.__exit__(None,None,None)
db.checkpoint()
sql="select ts from logs where ts between 4 and 7"
ctx=db.snapshot()
opened=Table.open(ctx.__enter__(),"logs")' 'list(execute(db,sql))' '[(row[0],) for _,row in opened.range("ts",4,7)]' -n 40 -g 1
```

```text
Execute SQL and explain the exact instruction stream
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 40 × 1 ops per trial
current: 323453.77 ns/op (range 313300.47–354670.75)
ideal: 54437.88 ns/op (range 52805.38–55500.60)
practical estimate (observed Q1): 314570.57 ns/op
Practical / ideal throughput: 17.3%
Current / practical throughput: 97.3%
```

## 105 · Verify EXPLAIN and cross-table SQL results

Assert the first opcode and instruction numbering for scans, ranges and ranked searches. Check duplicates, score order and join filters on persistent tables. 112 tests passed.

Explain a selective range query on a warm 32-row database. Copying the precomputed plan omits opening the snapshot, binding and compilation. Neither path fetches the selected rows.

```sh
python3 -m bench.measure 'Verify EXPLAIN and cross-table SQL results' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.sql.engine import execute
context.__exit__(None,None,None)
db.checkpoint()
sql="select ts from logs where ts between 4 and 7"
plan=list(execute(db,"explain "+sql))' 'list(execute(db,"explain "+sql))' 'plan.copy()' -n 60 -g 1
```

```text
Verify EXPLAIN and cross-table SQL results
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 60 × 1 ops per trial
current: 266699.70 ns/op (range 210197.50–362905.65)
ideal: 85.22 ns/op (range 70.95–143.93)
practical estimate (observed Q1): 260078.00 ns/op
Practical / ideal throughput: 0.0%
Current / practical throughput: 97.5%
```

## 106 · Allow a forced full scan for ranked comparisons

Reuse the independent scan scorer for simple top-K queries and show SCAN_SCORE in the forced plan. Verify both score lists in benchmark setup. 112 tests passed.

Retokenize 32 warm rows, rank four hits and return three. The scan proxy reads all rows and returns their timestamps, omitting tokenization, hit spooling, ranking and winner fetches. The extra projections make this an approximate reference.

```sh
python3 -m bench.measure 'Allow a forced full scan for ranked comparisons' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.sql.engine import execute
context.__exit__(None,None,None)
db.checkpoint()
sql="select ts from logs where ts between 4 and 7"
text="select ts,score from logs where match(body,'"'"'alert'"'"') limit 3"
assert list(execute(db,text))==list(execute(db,text,indexes=False))' 'list(execute(db,text,indexes=False))' 'list(execute(db,"select ts from logs",indexes=False))' -n 10 -g 1
```

```text
Allow a forced full scan for ranked comparisons
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 10 × 1 ops per trial
current: 705404.90 ns/op (range 681884.40–965273.50)
ideal: 437770.70 ns/op (range 434146.60–657178.40)
practical estimate (observed Q1): 698596.50 ns/op
Practical / ideal throughput: 62.7%
Current / practical throughput: 99.0%
```

## 107 · Expose SQL and checkpoint operations on the CLI

Read SQL from an argument or one statement per line and emit JSON arrays. Test a separate checkpoint process, two queries and a failing projection. 113 tests passed.

Launch a fresh CLI on a checkpointed database, execute one indexed query and capture four lines. The proxy starts cat to copy prebuilt bytes and skips interpreter startup, SQL, VM, database access and JSON encoding.

```sh
python3 -m bench.measure 'Expose SQL and checkpoint operations on the CLI' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.sql.engine import execute
context.__exit__(None,None,None)
db.checkpoint()
sql="select ts from logs where ts between 4 and 7"
import subprocess,sys
args=[sys.executable,"-m","pydb_vm","sql",db.path,sql]
out=db.path.parent/"expected"
out.write_text("[4]\n[5]\n[6]\n[7]\n")
assert subprocess.check_output(args)==out.read_bytes()' 'subprocess.check_output(args)' 'subprocess.check_output(["cat",out])' -n 1 -g 2
```

```text
Expose SQL and checkpoint operations on the CLI
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 2 groups × 1 × 1 ops per trial
current: 78478093.00 ns/op (range 73332350.00–88070134.49)
ideal: 2797168.49 ns/op (range 2750056.00–3249810.50)
practical estimate (observed Q1): 74157697.50 ns/op
Practical / ideal throughput: 3.8%
Current / practical throughput: 94.5%
```

## 108 · Generate and verify synthetic log batches

Generate fixed-size ASCII logs with controlled keyword frequencies. Verify every inserted timestamp and body from a new snapshot after checkpoint, exercising eviction with a four-frame test pool. 114 tests passed.

Insert and read back three 8 KiB logs in one checkpointed batch using an eight-frame pool. Table creation is outside the clock. The proxy generates, writes, syncs and checks the same ASCII bytes at known offsets in a flat file. It skips SQL tuple encoding, overflow chains, index maintenance, locking, WAL and checkpoint replacement.

```sh
python3 -m bench.measure 'Generate and verify synthetic log batches' 'from tempfile import TemporaryDirectory, TemporaryFile
from pydb_vm.database import Database
from pydb_vm.sql.storage import Table
from bench.corpus import log_body
import os
folder = TemporaryDirectory(dir=".")
db = Database(folder.name + "/db", pool_capacity=8)
file = TemporaryFile(dir=folder.name)
fd = file.fileno()
def direct(stamps):
    for ts in stamps:
        os.pwrite(fd, log_body(ts, 8192).encode("ascii"), ts*8192)
    os.fsync(fd)
    for ts in stamps:
        if os.pread(fd, 8192, ts*8192).decode("ascii") != log_body(ts, 8192):
            raise RuntimeError
from bench.corpus import _batch
with db.transaction() as tx:
    Table.create(tx, "logs", (("ts", "int"), ("body", "text")))
db.checkpoint()
stamps = range(31, 34)' '_batch(db, stamps, 8192)' 'direct(stamps)' -n 1 -g 3
```

```text
Generate and verify synthetic log batches
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 3 groups × 1 × 1 ops per trial
current: 9233637.99 ns/op (range 7940819.00–10662151.67)
ideal: 701135.33 ns/op (range 678922.32–758979.66)
practical estimate (observed Q1): 8515196.01 ns/op
Practical / ideal throughput: 8.2%
Current / practical throughput: 92.2%
```

## 109 · Measure checkpointed corpus ingestion and memory

Collect Linux RSS samples, process peak RSS, pool counters and database size. Check a partial final batch and verify ranked search on a five-document fixture. 115 tests passed.

Create a table, insert and read back five 8 KiB logs in three checkpointed batches with an eight-frame pool. The timing includes memory sampling and excludes database wrapper construction. The proxy generates, writes, syncs and checks the same ASCII bytes at known offsets in a flat file. It skips SQL tuple encoding, overflow chains, index maintenance, locking, WAL and checkpoint replacement. The proxy also omits schema creation and process metrics. This small trial does not establish large-corpus memory behavior.

```sh
python3 -m bench.measure 'Measure checkpointed corpus ingestion and memory' 'from tempfile import TemporaryDirectory, TemporaryFile
from pydb_vm.database import Database
from pydb_vm.sql.storage import Table
from bench.corpus import log_body
import os
folder = TemporaryDirectory(dir=".")
db = Database(folder.name + "/db", pool_capacity=8)
file = TemporaryFile(dir=folder.name)
fd = file.fileno()
def direct(stamps):
    for ts in stamps:
        os.pwrite(fd, log_body(ts, 8192).encode("ascii"), ts*8192)
    os.fsync(fd)
    for ts in stamps:
        if os.pread(fd, 8192, ts*8192).decode("ascii") != log_body(ts, 8192):
            raise RuntimeError
from bench.corpus import populate' 'populate(db, 5, 8192, 2)' 'for start in range(0, 5, 2): direct(range(start, min(start+2, 5)))' -n 1 -g 2
```

```text
Measure checkpointed corpus ingestion and memory
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 2 groups × 1 × 1 ops per trial
current: 23722834.00 ns/op (range 23374714.50–28817780.49)
ideal: 2049561.98 ns/op (range 1841072.01–2156476.50)
practical estimate (observed Q1): 23526390.51 ns/op
Practical / ideal throughput: 8.7%
Current / practical throughput: 99.2%
```

## 110 · Check selective SQL against forced scans

Execute the same SQL with and without indexes in new pools. Compare timestamps, scores, order and EXPLAIN on 34 synthetic logs. 116 tests passed.

Retrieve two timestamps from 34 checkpointed 256-byte bodies. Each query starts with an empty engine pool. The proxy uses two known IDs on an open, warm view and skips SQL, snapshot opening and index traversal.

```sh
python3 -m bench.measure 'Check selective SQL against forced scans' 'from tempfile import TemporaryDirectory
from pydb_vm.database import Database
from bench.corpus import populate
from bench.acceptance import RANGE, RANK, query
folder=TemporaryDirectory(dir=".")
db=Database(folder.name+"/db")
populate(db,34,256,17)
path=db.path
from pydb_vm.sql.storage import Table
ctx=db.snapshot()
table=Table.open(ctx.__enter__(),"logs")
ids=[rid for rid,_ in table.range("ts",27,28)]' 'query(path,RANGE,True)' '[(table.get(rid)[0],) for rid in ids]' -n 25 -g 1
```

```text
Check selective SQL against forced scans
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 25 × 1 ops per trial
current: 392488.00 ns/op (range 377653.92–422817.08)
ideal: 14725.72 ns/op (range 13710.64–15767.36)
practical estimate (observed Q1): 380556.76 ns/op
Practical / ideal throughput: 3.9%
Current / practical throughput: 97.0%
```

## 111 · Measure forced and indexed queries with new pools

Alternate scan and index order across repetitions. Time raw sequential reads and known-ID fetches as optimistic proxies. Fail on a wrong row, score or ordering. 117 tests passed.

Scan 34 rows of 256 bytes for a two-timestamp result. A sequential file read skips decoding, dispatch, comparison and projection. Its 1 MiB buffer allocation can dominate small fixtures.

```sh
python3 -m bench.measure 'Measure forced and indexed queries with new pools' 'from tempfile import TemporaryDirectory
from pydb_vm.database import Database
from bench.corpus import populate
from bench.acceptance import RANGE, RANK, query
folder=TemporaryDirectory(dir=".")
db=Database(folder.name+"/db")
populate(db,34,256,17)
path=db.path
from bench.acceptance import sequential' 'query(path,RANGE,False)' 'sequential(path)' -n 20 -g 1
```

```text
Measure forced and indexed queries with new pools
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 20 × 1 ops per trial
current: 498031.10 ns/op (range 475190.40–709514.75)
ideal: 41659.90 ns/op (range 39425.55–49986.50)
practical estimate (observed Q1): 488142.85 ns/op
Practical / ideal throughput: 8.5%
Current / practical throughput: 98.0%
```

## 112 · Package corpus and recovery checks in one command

Add an executable driver for the 512 MiB corpus, repeated query comparisons and 10,000-attempt fault test. Check the median speedup calculation separately. 118 tests passed.

Measure the indexed query component on 34 checkpointed 256-byte rows. Both paths open a fresh snapshot and pool. The proxy looks up the two known result IDs, skipping compilation, the index and ordering. Full-scale results require a separate run of ./bench.sh.

```sh
python3 -m bench.measure 'Package corpus and recovery checks in one command' 'from tempfile import TemporaryDirectory
from pydb_vm.database import Database
from bench.corpus import populate
from bench.acceptance import RANGE, RANK, query
folder=TemporaryDirectory(dir=".")
db=Database(folder.name+"/db")
populate(db,34,256,17)
path=db.path
from bench.acceptance import fetch
from pydb_vm.sql.storage import Table
with db.snapshot() as view:
    t=Table.open(view,"logs")
    ids=[rid for rid,_ in t.range("ts",27,28)]' 'query(path,RANGE,True)' 'fetch(path,ids)' -n 25 -g 1
```

```text
Package corpus and recovery checks in one command
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 25 × 1 ops per trial
current: 410041.36 ns/op (range 363318.12–447690.44)
ideal: 251499.08 ns/op (range 217666.84–264871.96)
practical estimate (observed Q1): 383348.48 ns/op
Practical / ideal throughput: 65.6%
Current / practical throughput: 93.5%
```

## 113 · Protect prefix selection against concurrent WAL repair

Probe the WAL lock from a separate descriptor. Require exclusive repair, shared validation and release before a reader consumes its snapshot. 119 tests passed.

Open a one-image WAL snapshot, copy its page and close the view. The proxy reads the known 4 KiB image directly, omitting validation, locks, view construction and pool operations.

```sh
python3 -m bench.measure 'Protect prefix selection against concurrent WAL repair' 'import tempfile, os
from pydb_vm.database import Database
folder=tempfile.TemporaryDirectory(dir=".")
db=Database(folder.name+"/db")
with db.transaction() as tx: tx.allocate()
log=db.log.open("rb")' 'with db.snapshot() as view: view.read(0)' 'os.pread(log.fileno(),4096,16)' -n 80 -g 1
```

```text
Protect prefix selection against concurrent WAL repair
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 80 × 1 ops per trial
current: 171291.08 ns/op (range 156311.34–204509.32)
ideal: 999.52 ns/op (range 940.96–1512.00)
practical estimate (observed Q1): 162254.81 ns/op
Practical / ideal throughput: 0.6%
Current / practical throughput: 94.7%
```

## 114 · Reject a missing WAL for a stamped database

Check page zero against the snapshot LSN before allowing reads or new writes. Reject a removed anchor and keep accepting unstamped legacy pages. 120 tests passed.

Open a checkpointed one-page snapshot and fetch its first page. The proxy uses its preopened file, bypassing the WAL, anchor check, locks and cache. A page-zero check cannot identify every mismatched pair of files.

```sh
python3 -m bench.measure 'Reject a missing WAL for a stamped database' 'import tempfile, os
from pydb_vm.database import Database
folder=tempfile.TemporaryDirectory(dir=".")
db=Database(folder.name+"/db")
with db.transaction() as tx: tx.allocate()
db.checkpoint()
f=db.path.open("rb")' 'with db.snapshot() as view: view.read(0)' 'os.pread(f.fileno(),4096,0)' -n 80 -g 1
```

```text
Reject a missing WAL for a stamped database
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 80 × 1 ops per trial
current: 267202.32 ns/op (range 176845.41–339417.94)
ideal: 1555.41 ns/op (range 998.30–2766.87)
practical estimate (observed Q1): 205292.51 ns/op
Practical / ideal throughput: 0.8%
Current / practical throughput: 76.8%
```

## 115 · Block unlogged raw inserts into typed databases

Check for a WAL or a stamped page under the writer lock. Verify rejection before and after checkpoint and compare database bytes and indexed results. 121 tests passed.

Reject one raw insert in a fresh process against a warm WAL-backed file. The proxy launches a failing command with the same input and captured pipes, omitting Python, validation, locking and diagnostics.

```sh
python3 -m bench.measure 'Block unlogged raw inserts into typed databases' 'import tempfile, os
from pydb_vm.database import Database
folder=tempfile.TemporaryDirectory(dir=".")
db=Database(folder.name+"/db")
with db.transaction() as tx: tx.allocate()
import subprocess,sys
cmd=[sys.executable,"-m","pydb_vm","insert",db.path]
assert subprocess.run(cmd,input=b"00\n",capture_output=True).returncode==2' 'subprocess.run(cmd,input=b"00\n",capture_output=True)' 'subprocess.run(["false"],input=b"00\n",capture_output=True)' -n 1 -g 2
```

```text
Block unlogged raw inserts into typed databases
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 2 groups × 1 × 1 ops per trial
current: 90567893.00 ns/op (range 70199095.00–115495605.99)
ideal: 4061171.00 ns/op (range 3711564.00–4533492.99)
practical estimate (observed Q1): 84722788.01 ns/op
Practical / ideal throughput: 4.8%
Current / practical throughput: 93.5%
```

## 116 · Honor scan hints on joins and disambiguate score columns

Select the join algorithm from the emitted opcode. Use qualified names for stored scores and expose the ranking under unqualified score during MATCH. 122 tests passed.

Nested-loop join over 32 rows and one inner key. The proxy filters the same outer scan by the known inner key, eliminating repeated inner scans and the second catalog binding.

```sh
python3 -m bench.measure 'Honor scan hints on joins and disambiguate score columns' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.sql.engine import execute
context.__exit__(None,None,None)
db.checkpoint()
list(execute(db,"create table meta(ts int)"))
list(execute(db,"insert into meta values (2)"))
db.checkpoint()
q="select logs.ts from logs join meta on logs.ts=meta.ts"
assert list(execute(db,q))==list(execute(db,q,indexes=False))' 'list(execute(db,q,indexes=False))' 'list(execute(db,"select ts from logs where ts=2",indexes=False))' -n 8 -g 1
```

```text
Honor scan hints on joins and disambiguate score columns
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 8 × 1 ops per trial
current: 1135201.50 ns/op (range 973159.87–2061567.50)
ideal: 643645.75 ns/op (range 434382.00–800945.25)
practical estimate (observed Q1): 1048983.00 ns/op
Practical / ideal throughput: 61.4%
Current / practical throughput: 92.4%
```

## 117 · Compare indexed ingestion with a synced flat file

Generate, sync and verify identical bodies with and without database indexes. Check that both methods process a short final batch. 123 tests passed.

Create and verify three 8 KiB logs in two batches, including temporary file setup and cleanup in the timed expressions. The flat proxy skips typed rows, index construction, WAL, locking, checkpoints and RSS sampling. It uses known offsets with one fsync per batch. Reproduce the separate full-size three-trial comparison with python3 -m bench.ingest_perf.

```sh
python3 -m bench.measure 'Compare indexed ingestion with a synced flat file' 'from bench.ingest_perf import flat,indexed' 'indexed(3,8192,2)' 'flat(3,8192,2)' -n 1 -g 2
```

```text
Compare indexed ingestion with a synced flat file
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 2 groups × 1 × 1 ops per trial
current: 19167538.99 ns/op (range 15861901.50–20061159.00)
ideal: 1427011.52 ns/op (range 1329009.48–1602022.52)
practical estimate (observed Q1): 17758088.00 ns/op
Practical / ideal throughput: 8.0%
Current / practical throughput: 92.6%
```

## 118 · Report recovery outcomes and reject wrong payloads under optimization

Keep payload comparisons enabled under python -O. Inject an incorrect recovered value and verify that the harness fails. Print the three outcome counts separately. 124 tests passed.

Sync a two-image transaction as in the fault workload on a fresh descriptor. The preframed proxy uses one 8,252-byte write and fsync, skipping serialization, individual frame writes and validation. The latency excludes kills and readback.

```sh
python3 -m bench.measure 'Report recovery outcomes and reject wrong payloads under optimization' 'import tempfile,os
from pydb_vm.io_layer import wal
from pydb_vm.io_layer.page import empty_page
f=tempfile.TemporaryFile(dir=".")
fd=f.fileno()
writer=wal.WalWriter(fd)
pages=[(i,empty_page(i)) for i in range(2)]
def stamped(i):
    p=empty_page(i)
    p[4:12]=(i+1).to_bytes(8,"little")
    return wal.frame(wal.IMAGE,i+1,i,p)
raw=stamped(0)+stamped(1)+wal.frame(wal.COMMIT,3,2)' 'writer.commit(pages)' 'os.pwrite(fd,raw,0); os.fsync(fd)' -n 1 -g 6
```

```text
Report recovery outcomes and reject wrong payloads under optimization
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 6 groups × 1 × 1 ops per trial
current: 615915.34 ns/op (range 605952.33–635771.16)
ideal: 605901.83 ns/op (range 596299.50–673815.83)
practical estimate (observed Q1): 611619.16 ns/op
Practical / ideal throughput: 99.1%
Current / practical throughput: 99.3%
```

## 119 · Publish architecture and full-scale acceptance evidence

Verify the documented ranked query and EXPLAIN after checkpointing. Record the Linux memory profile, matched timings and crash outcomes in the acceptance report. 125 tests passed.

Execute a ranked SQL query for two of four matches among 32 checkpointed documents. The proxy projects two known scored IDs on a preopened view, omitting snapshot creation, SQL compilation, scoring and selection. The larger matched comparisons appear at the top of this ledger.

```sh
python3 -m bench.measure 'Publish architecture and full-scale acceptance evidence' 'import tempfile; from pydb_vm.database import Database; d=tempfile.TemporaryDirectory(dir="."); db=Database(d.name+"/db",pool_capacity=8); cols=(("ts","int"),("cost","float"),("body","text")); from pydb_vm.sql.storage import Table
with db.transaction() as tx:
    table=Table.create(tx,"logs",cols)
    for i in range(32):
        table.insert((i,0.5,"alert" if i%8==0 else "ok"))
context=db.snapshot()
view=context.__enter__()
table=Table.open(view,"logs")
from pydb_vm.vm.machine import run
tables={"logs":table}
from pydb_vm.sql.engine import execute
context.__exit__(None,None,None)
db.checkpoint()
sql="select ts, score from logs where match(body,'"'"'alert'"'"') order by score desc limit 2"
hits=list(execute(db,sql))
assert hits==list(execute(db,sql,indexes=False))
ctx=db.snapshot()
opened=Table.open(ctx.__enter__(),"logs")
winners=opened.rank("body","alert",2)' 'list(execute(db,sql))' '[(opened.get(i)[0],v) for i,v in winners]' -n 40 -g 1
```

```text
Publish architecture and full-scale acceptance evidence
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 40 × 1 ops per trial
current: 590779.28 ns/op (range 544563.25–724147.90)
ideal: 16757.18 ns/op (range 15528.20–27301.65)
practical estimate (observed Q1): 578713.62 ns/op
Practical / ideal throughput: 2.9%
Current / practical throughput: 98.0%
```

## 120 · Document the implementation in Git order

[The implementation guide](IMPLEMENTATION.md) links the preceding 119 revisions. Its CLI example returned timestamps 140 and 205. The check also verified the stored slot, typed bytes, record ID, term frequencies, both EXPLAIN programs and the post-checkpoint file sizes. All 125 tests passed. This documentation change corrects the test descriptions in 030 and 049. Their measurements are unchanged.

Time the filtered top-one search from the guide on three checkpointed log records in a temporary directory on ext4/NVMe. Each call reopens a snapshot on the same handle with warm engine and Linux caches. The current path parses, plans, scores both candidates, filters, orders and projects. The ideal proxy opens a snapshot and the same table, then fetches the already known winning ID and score. It skips SQL compilation, discovery, scoring and filtering. A setup assertion verifies identical output. No write, checkpoint or CLI startup is timed.

The practical estimate uses the third-fastest of nine full trial means. It describes favorable observed performance on this implementation. The current median reaches 96.2% of practical throughput and 39.2% of proxy throughput. The practical estimate reaches 40.8% of the proxy. The direct fetch skips necessary work, so this gap does not measure a realizable speedup. This fixture checks the explanatory example separately from the 512 MiB acceptance workload.

```sh
python3 -m bench.measure 'Document the implementation in Git order' 'import tempfile
from pydb_vm.database import Database
from pydb_vm.sql.engine import execute
from pydb_vm.sql.storage import Table
directory=tempfile.TemporaryDirectory(dir=".")
db=Database(directory.name+"/logs.db")
list(execute(db,"CREATE TABLE logs (ts INT, cost FLOAT, body TEXT)"))
for values in ("101,0.1,'"'"'mirror online'"'"'","140,2.3,'"'"'mirror outage outage'"'"'","205,1.2,'"'"'outage resolved'"'"'"):
    list(execute(db,"INSERT INTO logs VALUES ("+values+")"))
db.checkpoint()
sql="SELECT ts, score FROM logs WHERE MATCH(body,'"'"'outage'"'"') AND ts > 150 ORDER BY score DESC LIMIT 1"
with db.snapshot() as view:
    t=Table.open(view,"logs")
    hit,score=t.rank("body","outage",2)[1]
def direct():
    with db.snapshot() as snapshot:
        return [(Table.open(snapshot,"logs").get(hit)[0],score)]
assert list(execute(db,sql))==direct() and direct()[0][0]==205' 'list(execute(db,sql))' 'direct()' -n 100 -g 1
```

```text
Document the implementation in Git order
Intel(R) Core(TM) i7-10750H CPU @ 2.60GHz 7.0.0-48-generic CPython 3.14.4
1 thread; 9 trials; 1 groups × 100 × 1 ops per trial
current: 455896.51 ns/op (range 424694.73–570549.85)
ideal: 178806.53 ns/op (range 159550.51–258569.36)
practical estimate (observed Q1): 438633.38 ns/op
Practical / ideal throughput: 40.8%
Current / practical throughput: 96.2%
```

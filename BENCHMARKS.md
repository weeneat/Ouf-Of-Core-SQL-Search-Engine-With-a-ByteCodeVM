# Per-commit performance evidence

Each numbered entry belongs to the commit that introduced it. Times are medians of trial averages. Parentheses show their minimum and maximum. The first throughput percentage is practical divided by ideal, the second is current divided by practical. Results above 100% mean the current code beat the chosen practical comparison.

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

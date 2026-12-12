# Per-commit performance evidence

Each numbered entry belongs to the commit that introduced it. Times are medians of trial averages. Parentheses show their minimum and maximum. The first throughput percentage is practical divided by ideal, the second is current divided by practical. Results above 100% mean the current code beat the chosen practical comparison.

## 010 · Benchmark runner and header baseline

Run `PYTHONPATH=. python3 bench/header_perf.py` on Linux. A single thread repeatedly decodes the same warm, empty 4,096-byte page. CPython 3.14.4, Intel Core i7-10750H, Linux 7.0.0-48-generic, nine trials of 10,000 calls. Each implementation checks a prebuilt fixture before timing starts.

| Current ns/op | Practical ns/op | Ideal proxy ns/op | Practical / ideal | Current / practical |
| ---: | ---: | ---: | ---: | ---: |
| 583.24 (571.99–593.82) | 608.22 (591.65–636.33) | 95.09 (93.08–98.60) | 15.6% | 104.3% |

The practical comparison decodes the fields directly, checks region bounds and returns the same named tuple. The optimistic proxy only unpacks four integers. None of these paths scans any slots. The measured data support retaining the current reader. All three operations take constant time and additional space with respect to page occupancy.

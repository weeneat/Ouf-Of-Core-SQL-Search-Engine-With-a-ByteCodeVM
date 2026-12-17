# 009 · How fast could a page insert be on this machine?

This supplement to walkthrough 008 compares the current engine at `3ef25f6` with two local references. Both experiments used the Intel Core i7-10750H, Linux 7.0.0-48-generic x86-64, CPython 3.14.4 and GCC 15.2.0. Each process was pinned to logical CPU 0. The benchmark covers single-threaded inserts into warm 4 KiB pages. The engine and test code match walkthrough 008. [Source costs and CPython bytecode for the engine and all 11 tests](008-record-insertion-performance.md#complete-cpython-bytecode)

**For a 4,076-byte exact-fit insert**, the current code took 1.946 and 1.966 µs in two sessions. A validated Python prototype took 1.181 and 1.128 µs. An optimistic native write reference took 0.238 and 0.200 µs. Under these conditions, roughly 1.1–1.2 µs per insert is a demonstrated Python target. The two practical measurements reached **20.1% and 17.7% of native reference throughput**. The current implementation reached **60.7% and 57.4% of the prototype's throughput**.

## Where the targets come from

- **Ideal work.** For an arbitrary L-byte payload, the format allows the inserter to find the next slot in constant time. It can copy L bytes into the page, write a four-byte slot and update the four bytes holding the record boundary and slot count. Beyond the preallocated page and payload, constant-size working storage suffices. This gives a Θ(1 + L) time target. The logical footprint L + 8 describes fields written. Actual traffic depends on cache lines, write policies and reuse.
- **Machine reference.** A batched C loop copies the payload and writes those eight metadata bytes to each Python-owned page. It receives the starting boundary and slot count for the whole batch. It skips header decoding, error checks, a per-record Python call and returning a slot number. Its measured time is an optimistic reference for the write work on this CPU. A strict hardware latency floor would require further evidence about cache state, dependencies and sustained instruction and memory throughput.
- **Practical target.** A benchmark-only Python function checks the page length, decodes the header once, validates both boundaries and the available space, and returns the slot number. It copies through a `memoryview` and packs only the two mutable header fields. It passed all 11 existing tests when substituted for the current insert function. For each timed fixture, all 128 resulting pages matched the production output byte for byte. The actual engine still uses `read_page_header`, slice assignment and a full header write.
- **Observed gap.** Rates are the reciprocals of times. In session 2 the exact-fit prototype achieved `200.27 / 1128.40 = 17.7%` of the reference throughput. Current code achieved `1128.40 / 1965.62 = 57.4%` of the prototype throughput. Matching the prototype would reduce current latency by `1 − 1128.40 / 1965.62 = 42.6%`. These percentages describe the named implementations and workload. They do not measure CPU utilization or establish a maximum for Python.

## Matched timings and variability

Each time is the median of nine trial averages in **ns per insert**. Parentheses give the minimum and maximum trial averages within that session. Each trial timed 128 batches of 128 pages (16,384 inserts). The cases warmed up for 16 batches. All three implementations used the same page objects, payloads and starting state. Each batch reset the 512 KiB of page buffers before starting the clock. Native code was called once per batch, and both Python paths used the same per-page loop. The harness shuffled implementation order for each trial. Timing excludes page reset, compilation and verification.

| Session | Prior slots | Payload (B) | Native reference ns (range) | Python prototype ns (range) | Current ns (range) | Practical / reference throughput | Current / practical throughput |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 64 | 51.24 (49.62–53.12) | 1746.04 (1582.57–1806.54) | 2901.97 (2734.18–3042.08) | 2.9% | 60.2% |
| 1 | 0 | 4076 | 237.80 (191.13–260.41) | 1181.17 (1073.93–1899.57) | 1945.82 (1879.82–3425.36) | 20.1% | 60.7% |
| 1 | 815 | 1 | 47.59 (32.98–54.14) | 1749.97 (974.26–1872.08) | 3040.08 (2214.87–3324.32) | 2.7% | 57.6% |
| 2 | 0 | 64 | 38.00 (36.15–41.86) | 1014.21 (945.99–1037.67) | 1657.75 (1603.80–1685.28) | 3.7% | 61.2% |
| 2 | 0 | 4076 | 200.27 (193.15–231.09) | 1128.40 (1102.95–1424.81) | 1965.62 (1919.81–2031.26) | 17.7% | 57.4% |
| 2 | 815 | 1 | 32.35 (29.36–35.39) | 985.63 (948.24–1015.31) | 1679.51 (1646.23–1703.86) | 3.3% | 58.7% |

The nearly full page had 815 one-byte records and five bytes free, exactly enough for one additional byte and its slot. Small inserts spend a larger share of time on calling, decoding and validating. The 64-byte current-code median varied from 1.66 to 2.90 µs between sessions. Use the matched ratios within each session when judging headroom. The CPU frequency was free to vary, and the benchmark does not identify the source of the variation. Walkthrough 008 used a different scheduling and timing setup, so its earlier absolute times are a separate baseline.

## Reproduction

Save the following block as `/tmp/page_insert_targets.py`. From the repository root run `PYTHONPATH=. python3 /tmp/page_insert_targets.py` twice in separate processes with the default Python settings. The reference needs a local C compiler for this measurement. The production package uses the Python standard library. Source and shared library for the experiment live in a temporary directory. Output fields are prior slots, payload bytes, implementation, median ns, minimum ns and maximum ns.

```python
import ctypes as ct
import gc
import os
import random
import subprocess
import tempfile
import unittest
from pathlib import Path
from statistics import median
from struct import Struct
from time import perf_counter_ns
from unittest.mock import patch

from pydb_vm.io_layer import page as engine

BATCH, BATCHES, TRIALS = 128, 128, 9
HEADER, SLOT, P = engine.PAGE_HEADER, engine.SLOT, engine.PAGE_SIZE
BOUNDARIES = Struct("<HH")

def candidate(page, payload):
    if len(page) != P:
        raise ValueError(f"expected a {P}-byte page, got {len(page)} bytes")
    _, _, start, count = HEADER.unpack_from(page)
    slot = HEADER.size + count * SLOT.size
    if start > P:
        raise ValueError("record area starts beyond the end of the page")
    if slot > start:
        raise ValueError("slot directory overlaps the record area")
    length = len(payload)
    new_start = start - length
    if slot + SLOT.size > new_start:
        raise ValueError("page has insufficient space for the record and its slot")
    memoryview(page)[new_start:start] = payload
    SLOT.pack_into(page, slot, new_start, length)
    BOUNDARIES.pack_into(page, 12, new_start, count + 1)
    return count

native_source = r"""
#include <stddef.h>
#include <string.h>

static void put16(unsigned char *out, unsigned int value) {
    out[0] = (unsigned char)value;
    out[1] = (unsigned char)(value >> 8);
}

void fill_known_pages(unsigned char **pages, size_t n, const char *payload,
                      size_t length, unsigned int start, unsigned int count) {
    unsigned int offset = start - (unsigned int)length;
    for (size_t i = 0; i < n; i++) {
        unsigned char *p = pages[i];
        unsigned char *slot = p + 16 + 4 * count;
        memcpy(p + offset, payload, length);
        put16(slot, offset);
        put16(slot + 2, (unsigned int)length);
        put16(p + 12, offset);
        put16(p + 14, count + 1);
    }
}
"""

def python_batch(operation, pages, payload):
    for page in pages:
        operation(page, payload)

def compare(native, slots, size):
    template = engine.empty_page(513)
    for index in range(slots):
        assert engine.insert_record(template, b"d") == index
    start = engine.read_page_header(template).record_start
    payload = b"x" * size
    expected = bytearray(template)
    assert engine.insert_record(expected, payload) == slots
    pages = [bytearray(template) for _ in range(BATCH)]
    views = [(ct.c_ubyte * P).from_buffer(page) for page in pages]
    pointers = (ct.c_void_p * BATCH)(*map(ct.addressof, views))
    operations = {
        "reference": lambda: native(pointers, BATCH, payload, size, start, slots),
        "prototype": lambda: python_batch(candidate, pages, payload),
        "current": lambda: python_batch(engine.insert_record, pages, payload),
    }

    def batches(name, count):
        run = operations[name]
        total_ns = 0
        for _ in range(count):
            for page in pages:
                page[:] = template
            begin = perf_counter_ns()
            run()
            total_ns += perf_counter_ns() - begin
        assert all(page == expected for page in pages)
        return total_ns / (count * BATCH)

    samples = {name: [] for name in operations}
    for name in operations:
        batches(name, 16)
    rng = random.Random(513)
    for _ in range(TRIALS):
        order = list(operations)
        rng.shuffle(order)
        for name in order:
            samples[name].append(batches(name, BATCHES))
    for name, ns in samples.items():
        print(f"{slots},{size},{name},{median(ns):.2f},{min(ns):.2f},{max(ns):.2f}")

cpu = min(os.sched_getaffinity(0))
os.sched_setaffinity(0, {cpu})
print(f"CPU {cpu}", flush=True)
# Discover tests while the prototype is bound, since tests import the function by name.
with patch.object(engine, "insert_record", candidate):
    suite = unittest.defaultTestLoader.discover("tests")
    result = unittest.TextTestRunner().run(suite)
    assert result.wasSuccessful() and result.testsRun == 11
with tempfile.TemporaryDirectory() as temp:
    path = Path(temp)
    (path / "writes.c").write_text(native_source)
    subprocess.run(["cc", "-O3", "-march=native", "-fPIC", "-shared",
                    str(path / "writes.c"), "-o", str(path / "writes.so")], check=True)
    lib = ct.CDLL(str(path / "writes.so"))
    native = lib.fill_known_pages
    native.argtypes = [ct.POINTER(ct.c_void_p), ct.c_size_t, ct.c_char_p,
                       ct.c_size_t, ct.c_uint, ct.c_uint]
    native.restype = None
    gc.disable()
    for slots, size in [(0, 64), (0, 4076), (815, 1)]:
        compare(native, slots, size)
```

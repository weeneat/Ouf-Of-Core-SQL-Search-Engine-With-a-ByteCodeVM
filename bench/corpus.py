"""Generate fixed-size synthetic logs and verify all rows through a timestamp index."""
from hashlib import sha512
from pathlib import Path
from time import perf_counter

from pydb_vm.sql.storage import Table


def log_body(ts, size):
    hits = ts // 32 % 4 + 1 if ts % 32 == 0 else 0
    header = f"ts={ts:09d} " + "outage " * hits + "normal " * (4 - hits) + "\n"
    if size < len(header):
        raise ValueError("record is smaller than its log header")
    digest = sha512(header.encode("ascii")).hexdigest()
    line = f"INFO mirror status=200 sha512={digest}\n"
    lines, pad = divmod(size - len(header), len(line))
    return header + line * lines + " " * pad


def _batch(db, stamps, size):
    with db.transaction() as tx:
        logs = Table.open(tx, "logs")
        for ts in stamps:
            logs.insert((ts, log_body(ts, size)))
    db.checkpoint()
    with db.snapshot() as view:
        rows = Table.open(view, "logs").range("ts", stamps.start, stamps.stop - 1)
        for ts, (_, row) in zip(stamps, rows, strict=True):
            if row != (ts, log_body(ts, size)):
                raise RuntimeError(f"incorrect checkpointed log at timestamp {ts}")


def _memory():
    fields = Path("/proc/self/status").read_text().splitlines()
    return {s.split(":")[0]: int(s.split()[1]) for s in fields
            if s.startswith(("VmRSS:", "VmHWM:"))}


def populate(db, count=512, size=1048576, batch=16):
    """Measure creation, insertion, checkpoint and verification on a fresh database."""
    if min(count, size, batch) < 1:
        raise ValueError("positive workload parameters required")
    pool = db.pool
    start = perf_counter()
    samples = [(0, _memory()["VmRSS"])]
    with db.transaction() as tx:
        Table.create(tx, "logs", (("ts", "int"), ("body", "text")))
    for first in range(0, count, batch):
        end = min(first + batch, count)
        _batch(db, range(first, end), size)
        if end == count or end * size - samples[-1][0] >= 64 * 1024**2:
            samples.append((end * size, _memory()["VmRSS"]))
    return dict(seconds=perf_counter() - start, rows=count, body_bytes=count * size,
                database_bytes=db.path.stat().st_size, capacity=pool.capacity,
                peak_frames=pool.peak_frames, hits=pool.hits, misses=pool.misses,
                evictions=pool.evictions, hit_rate=pool.hits / (pool.hits + pool.misses),
                rss_kib=samples, peak_rss_kib=_memory()["VmHWM"])

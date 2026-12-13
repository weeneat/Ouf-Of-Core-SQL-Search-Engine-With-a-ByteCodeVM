"""Generate fixed-size synthetic logs and verify all rows through a timestamp index."""
from hashlib import sha512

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

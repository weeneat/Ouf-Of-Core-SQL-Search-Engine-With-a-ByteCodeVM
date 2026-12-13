"""Check selective SQL plans against complete scans on a checkpointed database."""
from time import perf_counter

from pydb_vm.database import Database
from pydb_vm.sql.engine import execute


RANGE = "SELECT ts FROM logs WHERE ts BETWEEN 27 AND 28 ORDER BY ts"
RANK = "SELECT ts, score FROM logs WHERE MATCH(body, 'outage') ORDER BY score DESC LIMIT 10"


def query(path, sql, indexed):
    """Start with an empty engine pool, leaving the Linux page cache alone."""
    db = Database(path)
    start = perf_counter()
    rows = list(execute(db, sql, indexes=indexed))
    elapsed = (perf_counter() - start) * 1000
    pool = db.pool
    return rows, elapsed, pool.hits, pool.misses, pool.peak_frames


def plan(path, sql, indexed):
    return list(execute(Database(path), "EXPLAIN " + sql, indexes=indexed))


def sequential(path):
    """Read the entire file, omitting page and record decoding."""
    block = bytearray(1 << 20)
    with path.open("rb", buffering=0) as data:
        while data.readinto(block):
            pass


def fetch(path, ids):
    """Read the known winning row IDs with a new pool, without computing them."""
    from pydb_vm.sql.storage import Table

    with Database(path).snapshot() as view:
        table = Table.open(view, "logs")
        return [table.get(rid)[0] for rid in ids]


def compare(path, sql, expected, repeats=3):
    from pydb_vm.sql.storage import Table

    with Database(path).snapshot() as view:
        table = Table.open(view, "logs")
        ids = [rid for ts in expected for rid, _ in table.range("ts", ts, ts)]
    if fetch(path, ids) != expected:
        raise RuntimeError("unexpected lookup results")
    result = {key: [] for key in ("scan", "index", "read_ms", "fetch_ms")}
    for trial in range(repeats):
        for indexed in ((True, False) if trial % 2 else (False, True)):
            rows, *sample = query(path, sql, indexed)
            if [r[0] for r in rows] != expected or ("rows" in result and result["rows"] != rows):
                raise RuntimeError("incorrect SQL rows or scores")
            result["rows"] = rows
            result["index" if indexed else "scan"].append(sample)
        for key, action in (("read_ms", lambda: sequential(path)), ("fetch_ms", lambda: fetch(path, ids))):
            start = perf_counter()
            action()
            result[key].append((perf_counter() - start) * 1000)
    result["plans"] = [plan(path, sql, indexed) for indexed in (False, True)]
    return result


def main():
    import json
    from tempfile import TemporaryDirectory
    from bench.corpus import populate, _memory

    with TemporaryDirectory(dir=".") as folder:
        db = Database(folder + "/logs")
        stats = populate(db)
        path = db.path
        del db
        print(json.dumps({"ingestion": stats}), flush=True)
        if (stats["body_bytes"] < 500_000_000 or stats["peak_frames"] != 8192
                or not stats["evictions"] or stats["database_bytes"] < stats["body_bytes"]):
            raise RuntimeError("corpus or pool acceptance check failed")
        for name, sql, expected in (("range", RANGE, [27, 28]),
                                    ("text", RANK, [96, 224, 352, 480, 64, 192, 320, 448, 32, 160])):
            stats = compare(path, sql, expected)
            for mode in ("index", "scan"):
                if any(sample[3] > 8192 for sample in stats[mode]):
                    raise RuntimeError("frame budget exceeded")
            stats["speedup"] = speedup(stats)
            print(json.dumps({name: stats}), flush=True)
        print(json.dumps({"memory_kib": _memory()}))


def speedup(stats):
    from statistics import median
    return median(r[0] for r in stats["scan"]) / median(r[0] for r in stats["index"])


if __name__ == "__main__":
    main()

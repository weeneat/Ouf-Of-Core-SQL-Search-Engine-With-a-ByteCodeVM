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

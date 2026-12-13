"""Compare checkpointed ingestion with a flat-file copy of the same log bodies."""
import json
import os
from tempfile import TemporaryDirectory, TemporaryFile
from time import perf_counter

from bench.corpus import log_body, populate
from pydb_vm.database import Database


def flat(count, size, batch):
    start = perf_counter()
    with TemporaryFile(dir=".", buffering=0) as data:
        for first in range(0, count, batch):
            stamps = range(first, min(first + batch, count))
            for ts in stamps:
                body = log_body(ts, size).encode("ascii")
                if os.pwrite(data.fileno(), body, ts * size) != size:
                    raise OSError("short flat write")
            os.fsync(data.fileno())
            for ts in stamps:
                raw = os.pread(data.fileno(), size, ts * size)
                if raw.decode("ascii") != log_body(ts, size):
                    raise RuntimeError("flat read mismatch")
        return perf_counter() - start


def indexed(count, size, batch):
    with TemporaryDirectory(dir=".") as d:
        return populate(Database(d + "/db"), count, size, batch)["seconds"]


if __name__ == "__main__":
    for trial in range(3):
        for run in ((flat, indexed) if trial % 2 else (indexed, flat)):
            print(json.dumps({run.__name__: run(512, 1048576, 16)}), flush=True)

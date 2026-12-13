"""Run via python3 -m bench.wal_crash_check SCRATCH_DIRECTORY [TRANSACTIONS]."""
from pathlib import Path
import os
import random
import sys
import tempfile

from bench.wal_faults import killed_commit, run_killed
from pydb_vm.io_layer import wal
from pydb_vm.io_layer.page import empty_page, insert_record, read_record


def check(directory, attempts=10_000):
    rng = random.Random(513)
    expected, kills = [], 0
    log = Path(directory, "redo")
    with open(Path(directory, "db"), "w+b") as db, wal.open_wal(log) as writer:
        for tx in range(attempts):
            payload = rng.randbytes(16)
            pages = [(j, empty_page(j)) for j in (2 * tx, 2 * tx + 1)]
            for _, page in pages:
                insert_record(page, payload)
            stage = rng.choice(("image", "commit", "synced")) if rng.randrange(100) == 0 else None
            if stage:
                run_killed(killed_commit, writer, pages, stage)
                writer = wal.WalWriter(writer.fd)
                kills += 1
            else:
                writer.commit(pages)
            expected.append(payload if stage in (None, "synced") else None)
    with open(Path(directory, "db"), "r+b") as db:
        wal.checkpoint(log, db.fileno())
        for tx, payload in enumerate(expected):
            for page_id in (2 * tx, 2 * tx + 1):
                image = os.pread(db.fileno(), 4096, page_id * 4096)
                if payload is None:
                    if any(image):
                        raise RuntimeError(f"uncommitted page {page_id}")
                elif read_record(image, 0) != payload:
                    raise RuntimeError(f"missing page {page_id}")
    committed = sum(p is not None for p in expected)
    acknowledged = attempts - kills
    print(f"{attempts} attempts, {kills} kills, {committed} complete transactions verified")
    print(f"{acknowledged} acknowledged, {committed - acknowledged} synced before death, "
          f"{attempts - committed} interrupted pairs absent")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(dir=sys.argv[1]) as directory:
        check(directory, int(sys.argv[2]) if len(sys.argv) > 2 else 10_000)

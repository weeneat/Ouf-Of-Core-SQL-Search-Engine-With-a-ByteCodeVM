"""A file-backed database with WAL snapshots and one writer."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
from tempfile import TemporaryFile

from .io_layer.snapshot import Snapshot


@contextmanager
def _lock(file, mode):
    fcntl.flock(file, mode)
    try:
        yield
    finally:
        fcntl.flock(file, fcntl.LOCK_UN)


class Database:
    def __init__(self, path):
        self.path = Path(path)
        self.log = self.path.with_name(self.path.name + ".wal")

    @contextmanager
    def _view(self, db, wal):
        with _lock(wal, fcntl.LOCK_SH):
            limit = os.fstat(wal).st_size
        with TemporaryFile(dir=self.path.parent) as index:
            yield Snapshot(db, wal, index.fileno(), limit)

    @contextmanager
    def snapshot(self):
        with self.path.open("rb") as db, _lock(db, fcntl.LOCK_SH):
            try:
                log = self.log.open("rb")
            except FileNotFoundError:
                log = TemporaryFile(dir=self.path.parent)
            with log, self._view(db.fileno(), log.fileno()) as view:
                yield view

"""A file-backed database with WAL snapshots and one writer."""
from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
from tempfile import TemporaryFile

from .buffer.pool import BufferPool
from .io_layer.snapshot import Snapshot, Transaction
from .io_layer.wal import checkpoint, open_wal


@contextmanager
def _lock(file, mode):
    fcntl.flock(file, mode)
    try:
        yield
    finally:
        fcntl.flock(file, fcntl.LOCK_UN)


class Database:
    def __init__(self, path, *, pool_capacity=8192):
        self.pool = BufferPool(None, pool_capacity)
        self.path = Path(path)
        self.log = self.path.with_name(self.path.name + ".wal")

    @contextmanager
    def _view(self, db, wal):
        with TemporaryFile(dir=self.path.parent) as index:
            with _lock(wal, fcntl.LOCK_SH):
                limit = os.fstat(wal).st_size
                view = Snapshot(db, wal, index.fileno(), limit, self.pool)
            if int.from_bytes(os.pread(db, 8, 4), "little") > view.lsn:
                raise ValueError("missing or stale WAL for checkpointed database")
            yield view

    @contextmanager
    def snapshot(self):
        with self.path.open("rb") as db, _lock(db, fcntl.LOCK_SH):
            try:
                log = self.log.open("rb")
            except FileNotFoundError:
                log = TemporaryFile(dir=self.path.parent)
            with log, self._view(db.fileno(), log.fileno()) as view:
                yield view

    @contextmanager
    def transaction(self):
        """Publish all staged pages after normal exit. An exception aborts the group."""
        fd = os.open(self.path, os.O_RDWR | os.O_CREAT, 0o600)
        with os.fdopen(fd, "r+b") as db, _lock(db, fcntl.LOCK_SH):
            mutex = self.path.with_name(self.path.name + ".writer")
            with mutex.open("a+b") as writer_lock, _lock(writer_lock, fcntl.LOCK_EX):
                with open_wal(self.log) as writer, self._view(fd, writer.fd) as base:
                    with TemporaryFile(dir=self.path.parent) as stage, TemporaryFile(dir=self.path.parent) as index:
                        tx = Transaction(base, stage.fileno(), index.fileno())
                        yield tx
                        if tx.end or tx.failed:
                            with _lock(writer.fd, fcntl.LOCK_EX):
                                writer.commit(tx.images())

    def checkpoint(self):
        """Wait for open views, install durable pages, then reclaim old WAL frames."""
        with self.path.open("r+b") as db, _lock(db, fcntl.LOCK_EX):
            return checkpoint(self.log, db.fileno())

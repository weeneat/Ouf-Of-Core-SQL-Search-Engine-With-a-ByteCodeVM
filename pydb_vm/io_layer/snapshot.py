"""Read a fixed committed WAL prefix over checkpointed database pages."""
from contextlib import contextmanager
import os

from ..buffer.pool import BufferPool
from .page import PAGE_SIZE, empty_page
from .pager import page_count, read_page
from .wal import CHECKSUM, PREFIX, _pread, _pwrite_all, committed_transactions


class Snapshot:
    def __init__(self, db, wal, index, limit, pool=None):
        self._db, self._wal, self._index = db, wal, index
        self.pool = pool if pool is not None else BufferPool(None)
        stat = os.fstat(db)
        self._base_id = (stat.st_dev, stat.st_ino, stat.st_mtime_ns, stat.st_ctime_ns)
        self.page_count, self.lsn = page_count(db), 0
        for self.lsn, pos, end in committed_transactions(wal, limit):
            while pos < end - PREFIX.size - CHECKSUM.size:
                _, _, page_id = PREFIX.unpack(_pread(wal, PREFIX.size, pos))
                data_offset = pos + PREFIX.size
                _pwrite_all(index, data_offset.to_bytes(8, "little"), page_id * 8)
                self.page_count = max(self.page_count, page_id + 1)
                pos = data_offset + PAGE_SIZE + CHECKSUM.size

    def read(self, page_id):
        if not 0 <= page_id < self.page_count:
            raise IndexError("page outside snapshot")
        key = self._base_id, self.lsn, page_id
        with self.pool.pin(key, load=self._load) as frame:
            return bytearray(frame)

    def _load(self, key):
        page_id = key[-1]
        pos = int.from_bytes(os.pread(self._index, 8, page_id * 8), "little")
        if pos:
            return bytearray(_pread(self._wal, PAGE_SIZE, pos))
        return read_page(self._db, page_id)


class Transaction:
    """Stage distinct after-images in a temporary file before WAL publication."""
    def __init__(self, base, stage_fd, index_fd):
        self._base, self._stage, self._index = base, stage_fd, index_fd
        self.page_count, self.lsn = base.page_count, base.lsn
        self.txid = self.lsn + 1
        self.end, self.failed = 0, False

    def _position(self, page_id):
        return int.from_bytes(os.pread(self._index, 8, page_id * 8), "little")

    def read(self, page_id):
        if not 0 <= page_id < self.page_count:
            raise IndexError("page outside transaction")
        value = self._position(page_id)
        if value:
            return bytearray(_pread(self._stage, PAGE_SIZE, value - 1))
        return self._base.read(page_id)

    def write(self, page_id, page):
        if not 0 <= page_id < self.page_count or len(page) != PAGE_SIZE:
            raise ValueError("invalid transaction page")
        if int.from_bytes(page[:4], "little") != page_id:
            raise ValueError("transaction page ID mismatch")
        pos = self._position(page_id)
        try:
            _pwrite_all(self._stage, page, pos - 1 if pos else self.end)
            if not pos:
                _pwrite_all(self._index, (self.end + 1).to_bytes(8, "little"), page_id * 8)
                self.end += PAGE_SIZE
        except OSError:
            self.failed = True
            raise

    def allocate(self):
        page_id = self.page_count
        fresh = empty_page(page_id)
        self.page_count += 1
        try:
            self.write(page_id, fresh)
        except Exception:
            self.page_count -= 1
            raise
        return page_id

    def images(self):
        if self.failed:
            raise RuntimeError("transaction staging failed")
        for pos in range(0, self.end, PAGE_SIZE):
            page = _pread(self._stage, PAGE_SIZE, pos)
            yield int.from_bytes(page[:4], "little"), page

    @contextmanager
    def mutation(self):
        try:
            yield
        except BaseException:
            self.failed = True
            raise

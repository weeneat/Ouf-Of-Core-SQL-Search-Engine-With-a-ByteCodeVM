"""Read a fixed committed WAL prefix over checkpointed database pages."""
import os

from .page import PAGE_SIZE
from .pager import page_count, read_page
from .wal import CHECKSUM, PREFIX, _pread, _pwrite_all, committed_transactions


class Snapshot:
    def __init__(self, db, wal, index, limit):
        self._db, self._wal, self._index = db, wal, index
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
        pos = int.from_bytes(os.pread(self._index, 8, page_id * 8), "little")
        if pos:
            return bytearray(_pread(self._wal, PAGE_SIZE, pos))
        return read_page(self._db, page_id)

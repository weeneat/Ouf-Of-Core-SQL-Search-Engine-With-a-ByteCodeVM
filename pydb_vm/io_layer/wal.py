"""Checksummed page-image and commit records for the write-ahead log."""
import fcntl
import os
from contextlib import contextmanager
import tempfile
from pathlib import Path
from struct import Struct
from zlib import crc32

from .page import PAGE_SIZE
from .pager import write_page

PREFIX = Struct("<4sQI")  # kind, monotonically increasing record LSN, page number or commit page count
PAGE_IDENTITY = Struct("<IQ")
CHECKSUM = Struct("<I")
IMAGE, COMMIT = b"IMG1", b"CMT1"


def frame(kind, lsn: int, number: int, payload: bytes = b"") -> bytes:
    if kind not in (IMAGE, COMMIT) or len(payload) != (PAGE_SIZE if kind == IMAGE else 0):
        raise ValueError("invalid WAL record type or payload length")
    if not 0 < lsn < 2**64 or not 0 <= number < 2**32:
        raise ValueError("WAL LSN or number out of range")
    body = PREFIX.pack(kind, lsn, number) + payload
    return body + CHECKSUM.pack(crc32(body))


def decode_frame(raw: bytes) -> tuple[bytes, int, int, bytes]:
    if len(raw) < PREFIX.size + CHECKSUM.size:
        raise ValueError("short WAL record")
    kind, lsn, number = PREFIX.unpack_from(raw)
    expected = PREFIX.size + CHECKSUM.size + (PAGE_SIZE if kind == IMAGE else 0)
    if kind not in (IMAGE, COMMIT) or not lsn or len(raw) != expected:
        raise ValueError("invalid WAL record")
    body = memoryview(raw)[:-CHECKSUM.size]
    if CHECKSUM.unpack_from(raw, len(body))[0] != crc32(body):
        raise ValueError("WAL checksum mismatch")
    return kind, lsn, number, bytes(body[PREFIX.size:])


def _pread(fd, size, offset):
    """Read up to size bytes, retrying short positional reads until EOF."""
    data = bytearray()
    while len(data) < size:
        chunk = os.pread(fd, size - len(data), offset + len(data))
        if not chunk:
            break
        data.extend(chunk)
    return bytes(data)


def read_frame_at(fd: int, offset: int):
    """Return (decoded frame, next offset), or None at an incomplete tail."""
    header = _pread(fd, PREFIX.size, offset)
    if len(header) < PREFIX.size:
        return None
    kind, _, _ = PREFIX.unpack(header)
    if kind not in (IMAGE, COMMIT):
        raise ValueError("unknown WAL record type")
    size = CHECKSUM.size + (PAGE_SIZE if kind == IMAGE else 0)
    tail = _pread(fd, size, offset + PREFIX.size)
    if len(tail) < size:
        return None
    return decode_frame(header + tail), offset + PREFIX.size + size


def committed_transactions(fd: int, limit=None):
    """Yield (commit LSN, first-frame offset, end offset) for committed groups."""
    start = offset = previous_lsn = image_count = 0
    while limit is None or offset < limit:
        item = read_frame_at(fd, offset)
        if item is None or (limit is not None and item[1] > limit):
            break
        (kind, lsn, number, payload), offset = item
        if lsn <= previous_lsn:
            raise ValueError("WAL LSNs must increase")
        previous_lsn = lsn
        if kind == IMAGE:
            if PAGE_IDENTITY.unpack_from(payload) != (number, lsn):
                raise ValueError("WAL page identity mismatch")
            image_count += 1
        else:
            if number != image_count:
                raise ValueError("WAL commit page count mismatch")
            yield lsn, start, offset
            start, image_count = offset, 0


def _pwrite_all(fd, raw, offset):
    remaining = memoryview(raw)
    while remaining:
        written = os.pwrite(fd, remaining, offset)
        if not written:
            raise OSError("short WAL write without progress")
        offset += written
        remaining = remaining[written:]
    return offset


class WalWriter:
    """Own appends to a non-O_APPEND descriptor under an external writer lock."""

    def __init__(self, fd):
        self.fd = fd
        self.lsn = self.end = 0
        for self.lsn, _, self.end in committed_transactions(fd):
            pass
        if os.fstat(fd).st_size != self.end:
            os.ftruncate(fd, self.end)
            os.fsync(fd)
        self.ready = True

    def commit(self, pages):
        """Sync (page_id, 4 KiB image) pairs, returning the commit LSN."""
        if not self.ready:
            raise RuntimeError("reopen WAL after failed commit")
        self.ready = False
        pos, lsn, count = self.end, self.lsn, 0
        for page_id, page in pages:
            if len(page) != PAGE_SIZE or int.from_bytes(page[:4], "little") != page_id:
                raise ValueError("WAL image has invalid size or page ID")
            image = bytearray(page)
            lsn += 1
            image[4:12] = lsn.to_bytes(8, "little")
            pos = _pwrite_all(self.fd, frame(IMAGE, lsn, page_id, image), pos)
            count += 1
        commit_lsn = lsn + 1
        pos = _pwrite_all(self.fd, frame(COMMIT, commit_lsn, count), pos)
        os.fsync(self.fd)
        self.lsn, self.end, self.ready = commit_lsn, pos, True
        return commit_lsn


def replay(wal_fd, db_fd):
    """Redo verified committed transactions under the exclusive database lock."""
    last_lsn = 0
    for last_lsn, pos, end in committed_transactions(wal_fd):
        while pos < end:
            (kind, _, page_id, image), pos = read_frame_at(wal_fd, pos)
            if kind == IMAGE:
                write_page(db_fd, page_id, image)
    return last_lsn


def checkpoint(wal_path, db_fd):
    """Sync redo images, then replace the WAL. Close old writers and hold the lock."""
    path = Path(wal_path)
    with path.open("rb") as wal:
        lsn = replay(wal.fileno(), db_fd)
    os.fsync(db_fd)
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as anchor:
            temporary = Path(anchor.name)
            try:
                if lsn:
                    _pwrite_all(anchor.fileno(), frame(COMMIT, lsn, 0), 0)
                os.fsync(anchor.fileno())
                os.replace(temporary, path)
                os.fsync(directory)
            finally:
                temporary.unlink(missing_ok=True)
    finally:
        os.close(directory)
    return lsn


@contextmanager
def open_wal(path):
    """Open a positional writer and persist the name under the caller's writer lock."""
    path = Path(path)
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        # Tail repair can truncate bytes a new reader is still validating.
        fcntl.flock(fd, fcntl.LOCK_EX)
        writer = WalWriter(fd)
        fcntl.flock(fd, fcntl.LOCK_UN)
        yield writer
    finally:
        os.close(fd)

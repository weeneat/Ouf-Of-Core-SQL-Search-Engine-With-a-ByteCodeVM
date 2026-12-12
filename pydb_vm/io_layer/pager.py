"""Exact positional I/O for fixed-size database pages."""
from contextlib import contextmanager
import fcntl
import os


from .page import PAGE_SIZE, empty_page


def page_offset(page_id: int) -> int:
    if not 0 <= page_id < 2**32:
        raise ValueError("page ID must fit in an unsigned 32-bit field")
    return page_id * PAGE_SIZE


def read_page(fd: int, page_id: int) -> bytearray:
    """Read one mutable frame without disturbing the descriptor's file offset."""
    start = page_offset(page_id)
    page = bytearray()
    while len(page) < PAGE_SIZE:
        try:
            chunk = os.pread(fd, PAGE_SIZE - len(page), start + len(page))
        except InterruptedError:
            continue
        if not chunk:
            raise EOFError(f"incomplete page {page_id}: {len(page)} bytes available")
        page.extend(chunk)
    return page


def write_page(fd: int, page_id: int, page: bytes | bytearray) -> None:
    """Write a complete frame to a non-append descriptor without changing its cursor."""
    start = page_offset(page_id)
    if len(page) != PAGE_SIZE:
        raise ValueError(f"expected a {PAGE_SIZE}-byte page, got {len(page)} bytes")
    view = memoryview(page)
    written = 0
    while written < PAGE_SIZE:
        try:
            count = os.pwrite(fd, view[written:], start + written)
        except InterruptedError:
            continue
        if not count:
            raise OSError("page write made no progress")
        written += count


@contextmanager
def open_page_file(path, *, writable=False):
    """Open a reader or hold an exclusive writer lock for the context's lifetime."""
    flags = os.O_RDWR | os.O_CREAT if writable else os.O_RDONLY
    fd = os.open(path, flags, 0o600)
    try:
        if writable:
            fcntl.flock(fd, fcntl.LOCK_EX)
        yield fd
    finally:
        os.close(fd)


def page_count(fd: int) -> int:
    """Count complete frames, rejecting a torn trailing page."""
    count, trailing = divmod(os.fstat(fd).st_size, PAGE_SIZE)
    if trailing:
        raise ValueError(f"database ends with {trailing} bytes of a partial page")
    return count


def allocate_page(fd: int) -> int:
    """Append one empty frame while holding the file's exclusive writer lock."""
    page_id = page_count(fd)
    page = empty_page(page_id)
    try:
        write_page(fd, page_id, page)
    except OSError:
        os.ftruncate(fd, page_id * PAGE_SIZE)
        raise
    return page_id

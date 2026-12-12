"""Exact positional I/O for fixed-size database pages."""
import os

from .page import PAGE_SIZE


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

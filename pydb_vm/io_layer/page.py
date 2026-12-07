"""Binary layout for a 4 KiB slotted data page."""

from struct import Struct
from typing import NamedTuple

PAGE_SIZE = 4096
# Little-endian: page ID, log sequence number, start of records, slot count.
PAGE_HEADER = Struct("<IQHH")
# Each slot holds a two-byte record offset and a two-byte record length.
SLOT_SIZE = 4


class PageHeader(NamedTuple):
    page_id: int
    lsn: int
    record_start: int
    slot_count: int


def empty_page(page_id: int) -> bytearray:
    """Create a mutable data page with no records or slots."""
    if not 0 <= page_id < 2**32:
        raise ValueError("page ID must fit in an unsigned 32-bit field")
    page = bytearray(PAGE_SIZE)
    PAGE_HEADER.pack_into(page, 0, page_id, 0, PAGE_SIZE, 0)
    return page


def read_page_header(page: bytes | bytearray) -> PageHeader:
    """Decode a complete page's header and check its region boundaries."""
    if len(page) != PAGE_SIZE:
        raise ValueError(f"expected a {PAGE_SIZE}-byte page, got {len(page)} bytes")

    header = PageHeader(*PAGE_HEADER.unpack_from(page))
    slots_end = PAGE_HEADER.size + header.slot_count * SLOT_SIZE
    if header.record_start > PAGE_SIZE:
        raise ValueError("record area starts beyond the end of the page")
    if slots_end > header.record_start:
        raise ValueError("slot directory overlaps the record area")
    return header

"""Binary layout for a 4 KiB slotted data page."""

from struct import Struct
from typing import NamedTuple

PAGE_SIZE = 4096
# Little-endian: page ID, log sequence number, start of records, slot count.
PAGE_HEADER = Struct("<IQHH")
# Each slot holds a two-byte record offset and a two-byte record length.
SLOT = Struct("<HH")
SLOT_SIZE = SLOT.size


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


def insert_record(page: bytearray, payload: bytes) -> int:
    """Insert one payload in place and return its zero-based slot number.

    An empty payload still requires a slot. If space is insufficient, raise
    ValueError before writing any bytes.
    """
    header = read_page_header(page)
    length = len(payload)
    slot_offset = PAGE_HEADER.size + header.slot_count * SLOT_SIZE
    record_start = header.record_start - length
    if slot_offset + SLOT_SIZE > record_start:
        raise ValueError("page has insufficient space for the record and its slot")

    page[record_start:header.record_start] = payload
    SLOT.pack_into(page, slot_offset, record_start, length)
    PAGE_HEADER.pack_into(
        page, 0, header.page_id, header.lsn, record_start, header.slot_count + 1
    )
    return header.slot_count


def read_record(page: bytes | bytearray, slot_number: int) -> bytes:
    """Copy the payload of an existing zero-based slot."""
    header = read_page_header(page)
    if not 0 <= slot_number < header.slot_count:
        raise IndexError("slot number outside the directory")
    slot_offset = PAGE_HEADER.size + slot_number * SLOT_SIZE
    offset, length = SLOT.unpack_from(page, slot_offset)
    end = offset + length
    if offset < header.record_start or end > PAGE_SIZE:
        raise ValueError("slot points outside the record area")
    return bytes(memoryview(page)[offset:end])

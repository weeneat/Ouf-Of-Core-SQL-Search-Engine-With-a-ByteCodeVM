"""Binary layout for a 4 KiB slotted data page."""

from struct import Struct

PAGE_SIZE = 4096
# Little-endian: page ID, log sequence number, start of records, slot count.
PAGE_HEADER = Struct("<IQHH")


def empty_page(page_id: int) -> bytearray:
    """Create a mutable data page with no records or slots."""
    if not 0 <= page_id < 2**32:
        raise ValueError("page ID must fit in an unsigned 32-bit field")
    page = bytearray(PAGE_SIZE)
    PAGE_HEADER.pack_into(page, 0, page_id, 0, PAGE_SIZE, 0)
    return page

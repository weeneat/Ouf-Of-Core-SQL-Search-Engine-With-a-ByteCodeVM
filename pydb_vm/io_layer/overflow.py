"""Linked overflow pages for payloads larger than a slotted page."""
from struct import Struct

from .page import PAGE_SIZE

CHUNK = Struct("<IQ4sQH")  # page ID, LSN, tag, next page ID, byte count
TAG = b"OVF1"
END = 1 << 32
CAPACITY = PAGE_SIZE - CHUNK.size


def overflow_page(page_id, following, data):
    link = END if following is None else following
    if not 0 <= page_id < END or (following is not None and not 0 <= link < END) or link == page_id:
        raise ValueError("invalid overflow page link")
    if not 0 < len(data) <= CAPACITY or (link != END and len(data) != CAPACITY):
        raise ValueError("invalid overflow chunk length")
    page = bytearray(PAGE_SIZE)
    CHUNK.pack_into(page, 0, page_id, 0, TAG, link, len(data))
    page[CHUNK.size:CHUNK.size + len(data)] = data
    return page


def read_chunk(page, page_id):
    if len(page) != PAGE_SIZE:
        raise ValueError("short overflow page")
    identity, _, tag, link, length = CHUNK.unpack_from(page)
    if identity != page_id or tag != TAG or link > END or link == page_id:
        raise ValueError("invalid overflow page header")
    if not 0 < length <= CAPACITY or (link != END and length != CAPACITY):
        raise ValueError("invalid overflow chunk length")
    return (None if link == END else link), bytes(memoryview(page)[CHUNK.size:CHUNK.size + length])

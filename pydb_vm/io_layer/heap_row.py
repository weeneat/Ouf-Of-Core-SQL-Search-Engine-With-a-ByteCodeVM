"""Versioned heap envelopes; untagged slots preserve legacy payload bytes."""
from struct import Struct

from .page import PAGE_HEADER, PAGE_SIZE, SLOT, insert_record, read_page_header

VERSION = Struct("<QQ")
REFERENCE = Struct("<IQ")
RAW, INLINE, POINTER, DEAD = 0, 0x1000, 0x8000, 0x4000
LENGTH = 0x0fff


def entry(page, slot):
    header = read_page_header(page)
    if not 0 <= slot < header.slot_count:
        raise IndexError("slot number outside the directory")
    offset, word = SLOT.unpack_from(page, PAGE_HEADER.size + slot * SLOT.size)
    kind, length = word & ~LENGTH, word & LENGTH
    if kind not in (RAW, INLINE, POINTER, DEAD):
        raise ValueError("unknown heap slot type")
    if offset < header.record_start or offset + length > PAGE_SIZE:
        raise ValueError("heap slot points outside record area")
    return kind, bytes(memoryview(page)[offset:offset + length])


def put(page, kind, data):
    slot = insert_record(page, data)
    pos = PAGE_HEADER.size + slot * SLOT.size
    offset, length = SLOT.unpack_from(page, pos)
    SLOT.pack_into(page, pos, offset, kind | length)
    return slot

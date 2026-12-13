"""Versioned heap envelopes; untagged slots preserve legacy payload bytes."""
from struct import Struct

from .overflow import chain_chunks
from .page import PAGE_HEADER, PAGE_SIZE, SLOT, empty_page, insert_record, read_page_header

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


def row_at(view, page, slot):
    kind, data = entry(page, slot)
    if kind == RAW:
        return data
    if kind == DEAD:
        return None
    if len(data) < VERSION.size:
        raise ValueError("short tuple version")
    xmin, xmax = VERSION.unpack_from(data)
    if not xmin or (xmax and xmax < xmin):
        raise ValueError("invalid tuple version")
    visible_lsn = getattr(view, "txid", view.lsn)
    if xmin > visible_lsn or (xmax and xmax <= visible_lsn):
        return None
    if kind == INLINE:
        return data[VERSION.size:]
    if len(data) != VERSION.size + REFERENCE.size:
        raise ValueError("invalid overflow reference")
    first, total = REFERENCE.unpack_from(data, VERSION.size)
    return b"".join(chain_chunks(first, total, view.read, view.page_count))


def tombstone(page, slot, xmax):
    """Compact live payloads and keep all existing slot numbers stable."""
    kind, deleted = entry(page, slot)
    if kind == DEAD:
        raise KeyError("record was already deleted")
    header = read_page_header(page)
    compact = empty_page(header.page_id)
    compact[4:12] = page[4:12]
    if kind == RAW:
        marker = b""  # Legacy rows can be shorter than the version stamp.
    else:
        if len(deleted) < VERSION.size:
            raise ValueError("short tuple version")
        xmin, _ = VERSION.unpack_from(deleted)
        marker = VERSION.pack(xmin, xmax)
    for i in range(header.slot_count):
        other_kind, data = (DEAD, marker) if i == slot else entry(page, i)
        put(compact, other_kind, data)
    return compact

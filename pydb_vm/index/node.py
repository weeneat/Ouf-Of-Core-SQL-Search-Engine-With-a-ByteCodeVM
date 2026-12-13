"""Fixed-size B+ tree nodes ordered by (signed integer key, unsigned record ID)."""
from dataclasses import dataclass
from struct import Struct

from pydb_vm.io_layer.page import PAGE_SIZE

HEADER = Struct("<IQ4sHII")
LEAF, BRANCH = b"BPL1", b"BPI1"
ITEM = {LEAF: Struct("<qQ"), BRANCH: Struct("<qQI")}
MAX_FANOUT = (PAGE_SIZE - HEADER.size) // ITEM[BRANCH].size


@dataclass
class Node:
    kind: bytes
    items: list
    prev: int = 0
    next: int = 0
    lsn: int = 0

    def encode(self, page_id=0):
        page = bytearray(PAGE_SIZE)
        HEADER.pack_into(page, 0, page_id, self.lsn, self.kind, len(self.items), self.prev, self.next)
        layout = ITEM[self.kind]
        for n, item in enumerate(self.items):
            layout.pack_into(page, HEADER.size + n * layout.size, *item)
        return page

    @classmethod
    def decode(cls, page, capacity):
        _, lsn, kind, count, prev, nxt = HEADER.unpack_from(page)
        if kind not in ITEM or count > capacity or (kind == BRANCH and not count):
            raise ValueError("invalid B+ tree node header")
        layout = ITEM[kind]
        end = HEADER.size + layout.size * count
        items = list(layout.iter_unpack(memoryview(page)[HEADER.size:end]))
        if any(a[:2] >= b[:2] for a, b in zip(items, items[1:])):
            raise ValueError("B+ tree keys out of order")
        return cls(kind, items, prev, nxt, lsn)

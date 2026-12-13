"""A page-backed B+ tree. Keep its metadata page ID in the database catalog."""
from struct import Struct

from pydb_vm.io_layer.page import PAGE_SIZE
from .node import LEAF, MAX_FANOUT, Node

META = Struct("<IQ4sHII")


class BPlusTree:
    def __init__(self, pages, metadata):
        self.pages, self.metadata = pages, metadata
        owner, self.lsn, magic, self.capacity, self.root, self.free = META.unpack_from(pages.read(metadata))
        if owner != metadata or magic != b"BPT1" or not 3 <= self.capacity <= MAX_FANOUT or not self.root:
            raise ValueError("invalid B+ tree metadata")

    @classmethod
    def create(cls, pages, capacity=MAX_FANOUT):
        if not 3 <= capacity <= MAX_FANOUT:
            raise ValueError("invalid B+ tree fanout")
        metadata = pages.allocate()
        root = pages.allocate()
        pages.write(root, Node(LEAF, []).encode(root))
        page = bytearray(PAGE_SIZE)
        META.pack_into(page, 0, metadata, 0, b"BPT1", capacity, root, 0)
        pages.write(metadata, page)
        return cls(pages, metadata)

    def _read(self, page_id):
        frame = self.pages.read(page_id)
        if int.from_bytes(frame[:4], "little") != page_id:
            raise ValueError("index page ID differs from its position")
        return Node.decode(frame, self.capacity)

    def _save(self, page_id, node):
        self.pages.write(page_id, node.encode(page_id))

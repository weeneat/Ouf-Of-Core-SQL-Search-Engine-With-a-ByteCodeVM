"""Disk-backed inverted index with exact UTF-8 term identity."""
from struct import Struct

from pydb_vm.io_layer.page import PAGE_SIZE
from pydb_vm.io_layer.table import Heap
from .btree import BPlusTree

META = Struct("<IQ4sIIIIQQQ")


def _store(view, metadata, lsn, roots, counts):
    frame = bytearray(PAGE_SIZE)
    META.pack_into(frame, 0, metadata, lsn, b"TXT1", *roots, *counts)
    view.write(metadata, frame)


class TextIndex:
    def __init__(self, view, metadata):
        self.view, self.metadata = view, metadata
        owner, self.lsn, tag, *fields = META.unpack_from(view.read(metadata))
        self.roots = fields[:4]
        if owner != metadata or tag != b"TXT1" or len(set(self.roots + [owner])) != 5:
            raise ValueError("invalid text index metadata")
        self.doc_count, self.total_length, self.term_count = fields[4:]
        self.lexicon = Heap(view, self.roots[0])
        self.dictionary, self.postings_tree, self.lengths = (BPlusTree(view, i) for i in self.roots[1:])

    @classmethod
    def create(cls, tx):
        with tx.mutation():
            metadata = tx.allocate()
            roots = [Heap.create(tx).root] + [BPlusTree.create(tx).metadata for _ in range(3)]
            _store(tx, metadata, 0, roots, (0, 0, 0))
            return cls(tx, metadata)

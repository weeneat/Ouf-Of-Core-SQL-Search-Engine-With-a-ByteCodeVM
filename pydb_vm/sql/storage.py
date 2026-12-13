"""Persistent SQL catalog and typed tables over transactional heaps."""
import json

from pydb_vm.index.btree import BPlusTree
from pydb_vm.index.text import TextIndex
from pydb_vm.io_layer.table import Heap
from .row import decode, encode


def _validate(name, columns):
    names = [column for column, _ in columns]
    if not names or len(names) != len(set(names)):
        raise ValueError("missing or duplicate columns")
    if any(not key.isidentifier() or key != key.lower() for key in [name, *names]):
        raise ValueError("invalid SQL identifier")
    if any(kind not in ("int", "float", "text") for _, kind in columns):
        raise ValueError("unknown SQL type")


def _find(view, name):
    if not view.page_count:
        return None
    records = Heap(view, 0).scan()
    if next(records, (None, None))[1] != b"SQL1":
        raise ValueError("missing SQL catalog signature")
    for _, payload in records:
        table, columns, root, indexes = json.loads(payload)
        if table == name:
            _validate(name, columns)
            return tuple(map(tuple, columns)), root, indexes
    return None


class Table:
    def __init__(self, view, columns, root, indexes):
        self.view, self.columns = view, columns
        self.heap, self.indexes = Heap(view, root), indexes

    @classmethod
    def create(cls, tx, name, columns):
        _validate(name, columns)
        if _find(tx, name) is not None:
            raise ValueError(f"table {name} already exists")
        with tx.mutation():
            if not tx.page_count:
                Heap.create(tx).append(b"SQL1")
            root = Heap.create(tx).root
            classes = {"int": BPlusTree, "text": TextIndex}
            indexes = {key: classes[kind].create(tx).metadata
                       for key, kind in columns if kind in classes}
            entry = json.dumps((name, columns, root, indexes)).encode()
            Heap(tx, 0).append(entry)
            return cls(tx, tuple(columns), root, indexes)

    @classmethod
    def open(cls, view, name):
        record = _find(view, name)
        if record is None:
            raise ValueError(f"unknown table {name}")
        return cls(view, *record)

    def insert(self, values):
        payload = encode(self.columns, values)
        with self.view.mutation():
            page, slot = self.heap.append(payload)
            rid = (page << 16) | slot
            for (key, kind), value in zip(self.columns, values):
                if kind == "int":
                    BPlusTree(self.view, self.indexes[key]).insert(value, rid)
                elif kind == "text":
                    TextIndex(self.view, self.indexes[key]).add(rid, value)
            return rid

    def scan(self):
        for (page, slot), raw in self.heap.scan():
            yield (page << 16) | slot, decode(self.columns, raw)

    def get(self, rid):
        """Fetch a packed page/slot ID from this table's scan or index."""
        return decode(self.columns, self.heap.get(divmod(rid, 1 << 16)))

    def _index(self, column, kind):
        if (column, kind) not in self.columns:
            raise ValueError(f"expected {kind} column {column}")
        return self.indexes[column]

    def range(self, column, low, high):
        index = BPlusTree(self.view, self._index(column, "int"))
        for _, rid in index.scan(low, high):
            yield rid, self.get(rid)

    def rank(self, column, query, limit):
        index = TextIndex(self.view, self._index(column, "text"))
        return index.rank(query, limit)

    def scores(self, column, query):
        index = TextIndex(self.view, self._index(column, "text"))
        return index.scores(query)

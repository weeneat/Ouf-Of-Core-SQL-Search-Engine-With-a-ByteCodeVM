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

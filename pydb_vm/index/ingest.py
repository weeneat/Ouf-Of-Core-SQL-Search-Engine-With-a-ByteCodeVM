"""Publish a stream of documents in bounded transactions."""
from itertools import chain, islice

from .text import TextIndex


def ingest(db, metadata, documents, batch_size=128):
    """Commit and checkpoint each batch. A failure aborts the current batch."""
    if not isinstance(batch_size, int) or batch_size <= 0:
        raise ValueError("batch_size must be a positive integer")
    source = iter(documents)
    total = 0
    for first in source:
        with db.transaction() as tx:
            batch = chain((first,), islice(source, batch_size - 1))
            total += TextIndex(tx, metadata).add_many(batch)
        db.checkpoint()
    return total

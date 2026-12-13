"""Score a full table scan without using any index."""
from collections import Counter
from heapq import nsmallest
from struct import Struct
from tempfile import TemporaryFile

from pydb_vm.index.bm25 import bm25, inverse_frequency, tokens


def reference(table, column, query, limit):
    if limit < 0:
        raise ValueError("negative result limit")
    offset = table.columns.index((column, "text"))
    terms = Counter(tokens(query))
    frequency = Counter()
    count = total = 0
    record = Struct("<QQ" + "Q" * len(terms))
    with TemporaryFile(dir=".") as hits:
        for count, (rid, row) in enumerate(table.scan(), 1):
            tf = Counter()
            length = 0
            for length, term in enumerate(tokens(row[offset]), 1):
                if term in terms:
                    tf[term] += 1
            total += length
            if tf:
                frequency.update(tf.keys())
                hits.write(record.pack(rid, length, *(tf[t] for t in terms)))
        weights = [terms[t] * inverse_frequency(count, frequency[t]) for t in terms]
        hits.seek(0)

        def scores():
            while raw := hits.read(record.size):
                rid, size, *counts = record.unpack(raw)
                yield rid, sum(bm25(n, size, total / count, w)
                               for n, w in zip(counts, weights) if n)

        return nsmallest(limit, scores(), key=lambda hit: (-hit[1], hit[0]))

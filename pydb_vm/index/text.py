"""Disk-backed inverted index with exact UTF-8 term identity."""
from collections import Counter
from hashlib import blake2b
from heapq import merge, nsmallest
from itertools import groupby
from operator import itemgetter
from struct import Struct

from pydb_vm.io_layer.page import PAGE_SIZE
from pydb_vm.io_layer.table import Heap
from .btree import BPlusTree
from .bm25 import bm25, inverse_frequency, tokens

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

    def _resolve(self, word, create=False):
        raw = word.encode("utf-8")
        key = int.from_bytes(blake2b(raw, digest_size=8).digest(), "little", signed=True)
        for packed in self.dictionary.lookup(key):
            entry = self.lexicon.get(divmod(packed, 1 << 32))
            if len(entry) < 4:
                raise ValueError("truncated term dictionary entry")
            if entry[4:] == raw:
                return int.from_bytes(entry[:4], "little")
        if create:
            term_id = self.term_count
            page, slot = self.lexicon.append(term_id.to_bytes(4, "little") + raw)
            self.dictionary.insert(key, (page << 32) | slot)
            self.term_count += 1
            return term_id
        return None

    def _save_totals(self):
        _store(self.view, self.metadata, self.lsn, self.roots,
               (self.doc_count, self.total_length, self.term_count))

    def add(self, doc_id, text):
        """Index one Unicode document using its unique unsigned 64-bit ID."""
        if not isinstance(doc_id, int) or not 0 <= doc_id < 1 << 64:
            raise ValueError("document ID must be an unsigned 64-bit integer")
        doc_key = doc_id - (1 << 63)
        if next(self.lengths.lookup(doc_key), None) is not None:
            raise ValueError("document ID already indexed")
        frequencies = Counter(tokens(text))
        if any(freq >= 1 << 32 for freq in frequencies.values()):
            raise ValueError("term frequency exceeds the postings format")
        length = sum(frequencies.values())
        with self.view.mutation():
            self.lengths.insert(doc_key, length)
            for word, freq in frequencies.items():
                term_id = self._resolve(word, create=True)
                key = ((term_id << 32) | (doc_id >> 32)) - (1 << 63)
                value = ((doc_id & 0xffffffff) << 32) | freq
                self.postings_tree.insert(key, value)
            self.doc_count += 1
            self.total_length += length
            self._save_totals()

    def _postings(self, term_id):
        low = (term_id << 32) - (1 << 63)
        for key, value in self.postings_tree.scan(low, low + 0xffffffff):
            doc_id = ((key - low) << 32) | (value >> 32)
            frequency = value & 0xffffffff
            if not frequency:
                raise ValueError("invalid zero-frequency posting")
            yield doc_id, frequency

    def postings(self, term):
        """Yield (document ID, term frequency) in increasing document ID order."""
        parts = list(tokens(term))
        if len(parts) != 1:
            raise ValueError("postings requires one word")
        term_id = self._resolve(parts[0])
        if term_id is not None:
            yield from self._postings(term_id)

    def _weighted(self, word, qtf):
        term_id = self._resolve(word)
        if term_id is None:
            return
        df = sum(1 for _ in self._postings(term_id))
        weight = qtf * inverse_frequency(self.doc_count, df)
        for doc_id, frequency in self._postings(term_id):
            yield doc_id, frequency, weight

    def _scores(self, query):
        if not self.total_length:
            return
        average = self.total_length / self.doc_count
        streams = [self._weighted(term, n) for term, n in Counter(tokens(query)).items()]
        hits = merge(*streams, key=itemgetter(0))
        for doc_id, group in groupby(hits, key=itemgetter(0)):
            length = next(self.lengths.lookup(doc_id - (1 << 63)), None)
            if length is None:
                raise ValueError("posting references an unknown document")
            yield doc_id, sum(bm25(tf, length, average, weight) for _, tf, weight in group)

    def rank(self, query, limit):
        """Return top (document ID, score) pairs, breaking ties by smallest ID."""
        if limit < 0:
            raise ValueError("negative result limit")
        return nsmallest(limit, self._scores(query), key=lambda hit: (-hit[1], hit[0]))

    def add_many(self, documents):
        """Consume (document ID, text) pairs one document at a time."""
        count = 0
        for doc_id, text in documents:
            self.add(doc_id, text)
            count += 1
        return count

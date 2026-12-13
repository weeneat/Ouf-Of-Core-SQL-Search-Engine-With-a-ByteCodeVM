import math
import unittest

from pydb_vm.index.bm25 import bm25, inverse_frequency, tokens
from pydb_vm.index.text import TextIndex


class TextTests(unittest.TestCase):
    def test_unicode_and_repeated_terms(self):
        self.assertEqual(list(tokens("STRASSE/Straße β_2\n")), ["strasse", "strasse", "β", "2"])
        self.assertEqual(list(tokens("...")), [])

    def test_hand_computed_weight(self):
        idf = inverse_frequency(3, 2)
        self.assertAlmostEqual(idf, math.log(1.6))
        self.assertAlmostEqual(bm25(2, 2, 2, idf), math.log(1.6) * 4.4 / 3.2)


class DiskTextTests(unittest.TestCase):
    def setUp(self):
        from tempfile import TemporaryDirectory
        from pydb_vm.database import Database
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Database(folder.name + "/docs")
        with self.db.transaction() as tx:
            self.root = TextIndex.create(tx).metadata

    def test_open_empty_index(self):
        with self.db.snapshot() as view:
            self.assertEqual(TextIndex(view, self.root).doc_count, 0)

    def test_exact_terms_and_overflow_under_hash_collisions(self):
        from unittest.mock import patch
        with patch("pydb_vm.index.text.blake2b") as digest:
            digest.return_value.digest.return_value = bytes(8)
            with self.db.transaction() as tx:
                index = TextIndex(tx, self.root)
                self.assertEqual(index._resolve("alpha", True), 0)
                self.assertEqual(index._resolve("β" * 3000, True), 1)
                self.assertEqual(index._resolve("alpha", True), 0)
                index._save_totals()
            with self.db.snapshot() as view:
                index = TextIndex(view, self.root)
                self.assertEqual(index._resolve("β" * 3000), 1)
                self.assertIsNone(index._resolve("missing"))

    def test_persistent_lengths_include_empty_documents(self):
        with self.db.transaction() as tx:
            index = TextIndex(tx, self.root)
            index.add(0, "")
            index.add((1 << 64) - 1, "tea Tea coffee")
            with self.assertRaises(ValueError):
                index.add(0, "duplicate")
        with self.db.snapshot() as snapshot:
            index = TextIndex(snapshot, self.root)
            self.assertEqual((index.doc_count, index.total_length, index.term_count), (2, 3, 2))
            self.assertEqual(list(index.lengths.lookup((1 << 63) - 1)), [3])

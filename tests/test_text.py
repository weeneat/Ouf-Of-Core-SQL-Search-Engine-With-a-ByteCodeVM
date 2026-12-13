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

    def test_postings_preserve_document_ids_and_term_frequency(self):
        with self.db.transaction() as tx:
            index = TextIndex(tx, self.root)
            index.add(1 << 63, "tea")
            index.add(7, "tea TEA")
            index.add(2, "coffee")
        with self.db.snapshot() as view:
            index = TextIndex(view, self.root)
            self.assertEqual(list(index.postings("Tea")), [(7, 2), (1 << 63, 1)])
            self.assertEqual(list(index.postings("milk")), [])
            with self.assertRaises(ValueError):
                list(index.postings("tea and coffee"))

    def test_rank_matches_hand_scores_and_orders_ties(self):
        with self.db.transaction() as tx:
            index = TextIndex(tx, self.root)
            for doc_id, text in [(9, "coffee milk"), (5, "tea coffee"), (3, "tea tea")]:
                index.add(doc_id, text)
        with self.db.snapshot() as view:
            index = TextIndex(view, self.root)
            hits = index.rank("tea tea coffee", 2)
            self.assertEqual([doc for doc, _ in hits], [5, 3])
            self.assertAlmostEqual(hits[0][1], 3 * math.log(1.6))
            self.assertAlmostEqual(hits[1][1], 2.75 * math.log(1.6))
            self.assertEqual([doc for doc, _ in index.rank("coffee", 1)], [5])
            self.assertEqual(index.rank("missing", 10), [])
            self.assertEqual(index.rank("tea", 0), [])

    def test_ingest_commits_complete_batches(self):
        from pydb_vm.index.ingest import ingest
        with self.assertRaises(ValueError):
            ingest(self.db, self.root, iter([(1, "a"), (2, "a"), (3, "bad"), (1, "duplicate")]), 2)
        with self.db.snapshot() as snapshot:
            index = TextIndex(snapshot, self.root)
            self.assertEqual(index.doc_count, 2)
            self.assertEqual(list(index.postings("bad")), [])
        self.assertEqual(ingest(self.db, self.root, ((i, "b") for i in (3, 4, 5)), 2), 3)
        with self.db.snapshot() as snapshot:
            self.assertEqual(TextIndex(snapshot, self.root).doc_count, 5)

    def test_cli_ingest_and_query(self):
        import json
        import subprocess
        import sys
        cli = [sys.executable, "-m", "pydb_vm.text_cli"]
        path = str(self.db.path)
        root = subprocess.check_output([*cli, "create", path], text=True).strip()
        count = subprocess.check_output([*cli, "ingest", path, root], input='[7, "tea"]\n', text=True)
        self.assertEqual(count.strip(), "1")
        results = subprocess.check_output([*cli, "query", path, root, "tea"])
        self.assertEqual(json.loads(results)[0][0], 7)

import tempfile
import unittest

from bench.corpus import _batch, log_body
from pydb_vm.database import Database
from pydb_vm.sql.storage import Table


class CorpusTests(unittest.TestCase):
    def test_logs(self):
        for ts, expected in [(0, 1), (1, 0), (32, 2), (96, 4), (128, 1)]:
            body = log_body(ts, 8192)
            self.assertEqual(len(body.encode("ascii")), 8192)
            self.assertEqual(body.split().count("outage"), expected)
        with tempfile.TemporaryDirectory() as folder:
            db = Database(folder + "/db", pool_capacity=4)
            with db.transaction() as tx:
                Table.create(tx, "logs", (("ts", "int"), ("body", "text")))
            _batch(db, range(31, 34), 8192)
            self.assertGreater(db.pool.evictions, 0)

    def test_short_final_batch(self):
        from bench.corpus import populate

        with tempfile.TemporaryDirectory() as folder:
            db = Database(folder + "/db", pool_capacity=8)
            result = populate(db, 5, 8192, 2)
            self.assertEqual(result["peak_frames"], 8)
            self.assertEqual(result["body_bytes"], 5 * 8192)
            self.assertEqual(result["rss_kib"][-1][0], result["body_bytes"])
            self.assertGreater(result["database_bytes"], result["body_bytes"])
            with db.snapshot() as view:
                logs = Table.open(view, "logs")
                self.assertEqual([row[0] for _, row in logs.scan()], list(range(5)))
                rid, _ = logs.rank("body", "outage", 1)[0]
                self.assertEqual(logs.get(rid)[0], 0)

    def test_control_queries(self):
        from bench.corpus import populate
        from bench.acceptance import RANGE, RANK, plan, query

        with tempfile.TemporaryDirectory() as folder:
            db = Database(folder + "/db")
            populate(db, 34, 256, 17)
            for sql, fast, slow in ((RANGE, "SEEK_GE", "OPEN_CURSOR"),
                                    (RANK, "BM25_SCORE", "SCAN_SCORE")):
                self.assertEqual(plan(db.path, sql, True)[0][1], fast)
                self.assertEqual(plan(db.path, sql, False)[0][1], slow)
                hits = query(db.path, sql, True)[0]
                self.assertEqual(hits, query(db.path, sql, False)[0])
                expected = [27, 28] if sql == RANGE else [32, 0]
                self.assertEqual([hit[0] for hit in hits], expected)

    def test_comparison_repeats(self):
        from bench.corpus import populate
        from bench.acceptance import compare, RANK

        with tempfile.TemporaryDirectory() as folder:
            db = Database(folder + "/db")
            populate(db, 5, 256, 5)
            self.assertEqual(len(compare(db.path, RANK, [0], 2)["fetch_ms"]), 2)

    def test_speedup_uses_trial_medians(self):
        from bench.acceptance import speedup

        stats = {"scan": [[2], [10], [12]], "index": [[5], [2], [1]]}
        self.assertEqual(speedup(stats), 5)

    def test_ingest_comparison_verifies_a_partial_batch(self):
        from bench.ingest_perf import flat, indexed

        self.assertGreater(flat(3, 256, 2), 0)
        self.assertGreater(indexed(3, 256, 2), 0)

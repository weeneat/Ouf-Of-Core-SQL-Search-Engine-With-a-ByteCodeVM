from types import SimpleNamespace
import unittest

from pydb_vm.vm.machine import run


class MachineTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(3, "blue"), (1, "red"), (2, "blue")]
        self.table = SimpleNamespace(scan=lambda: enumerate(self.rows))
        self.tables = {"t": self.table}
        self.loop = [("NEXT", 0, 1), ("COLUMN", 2, 1, 0), ("YIELD_ROW", 2)]

    def test_scan_projects_one_register(self):
        code = [("OPEN_CURSOR", 0, "t"), *self.loop, ("JUMP", 1)]
        self.assertEqual(list(run(code, self.tables)), [(3,), (1,), (2,)])
        self.assertRaises(ValueError, list, run([("TYPO",)], self.tables))

    def test_filter_then_limit(self):
        code = [("OPEN_CURSOR", 0, "t"), ("EVAL_PRED", 0, 0, "between", 1, 2),
                ("EVAL_PRED", 0, 1, "!=", "blue", None), ("LIMIT", 0, 1),
                *self.loop, ("JUMP", 4)]
        self.assertEqual(list(run(code, self.tables)), [(1,)])
        code[3] = ("LIMIT", 0, 0)
        self.assertEqual(list(run(code, self.tables)), [])

    def test_index_and_score_cursors(self):
        self.table.range = lambda key, low, high: [(1, self.rows[1])]
        code = [("SEEK_GE", 0, "t", "n", 1, 1), *self.loop, ("JUMP", 1)]
        self.assertEqual(list(run(code, self.tables)), [(1,)])
        self.table.rank = lambda col, word, limit: [(0, 0.75)]
        self.table.get = self.rows.__getitem__
        code[0] = ("BM25_SCORE", 0, "t", "body", "blue", 1)
        code[2] = ("COLUMN", 2, 1, 2)
        self.assertEqual(list(run(code, self.tables)), [(0.75,)])

    def test_join_preserves_duplicates_and_filters_inner(self):
        from pydb_vm.vm.machine import joined

        table = SimpleNamespace(columns=(("k", "int"), ("label", "text")))
        pairs = [(2, "a"), (2, "b"), (3, "a")]
        table.range = lambda col, lo, hi: enumerate(p for p in pairs if p[0] == lo)
        table.scan = lambda: enumerate(pairs)
        self.assertEqual(list(joined([(2,)], 0, table, 0, ())), [(2, 2, "a"), (2, 2, "b")])
        test = [(0, ">", 2, None)]
        self.assertEqual(list(joined([("a",)], 0, table, 1, test)), [("a", 3, "a")])

    def test_order_by_and_limit(self):
        code = [("OPEN_CURSOR", 0, "t"), ("ORDER_BY", 0, 0, True, 2),
                *self.loop, ("JUMP", 2)]
        self.assertEqual(list(run(code, self.tables)), [(3,), (2,)])

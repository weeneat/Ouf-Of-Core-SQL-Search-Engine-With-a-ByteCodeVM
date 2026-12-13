from types import SimpleNamespace
import unittest

from pydb_vm.sql.compiler import Schema
from pydb_vm.sql.parser import parse


class CompilerTests(unittest.TestCase):
    def setUp(self):
        self.tables = {"t": SimpleNamespace(columns=(("id", "int"), ("body", "text"))),
                       "u": SimpleNamespace(columns=(("id", "int"), ("weight", "float")))}

    def test_qualified_bindings(self):
        schema = Schema(self.tables, "t", "u")
        self.assertEqual(schema.resolve("u.id"), 2)
        self.assertRaises(ValueError, schema.resolve, "id")
        bad = parse("select * from t where body between 'a' and 2")
        self.assertRaises(ValueError, schema.bind, bad.predicates[0])

    def test_access_path_retains_filters(self):
        from pydb_vm.sql.compiler import access

        schema = Schema(self.tables, "t")
        query = parse("select * from t where body = 'a' and id > 5")
        predicates = [schema.bind(p) for p in query.predicates]
        step, rest = access("t", schema, predicates)
        self.assertEqual(step, ("SEEK_GE", 0, "t", "id", 6, 2**63 - 1))
        self.assertEqual(rest, predicates[:1])
        self.assertEqual(access("t", schema, predicates, False)[1], predicates)
        self.assertEqual(access("t", schema, [(0, "<", 1.2, None)])[0][0], "OPEN_CURSOR")

    def test_compiled_range_and_scan_agree(self):
        from pydb_vm.sql.compiler import compile_select
        from pydb_vm.vm.machine import run

        rows = [(1, "y"), (2, "x"), (3, "y"), (4, "y")]
        self.tables["t"].scan = lambda: enumerate(rows)
        self.tables["t"].range = lambda k, lo, hi: enumerate(rows[:3])
        query = parse("select body,id from t where id <= 3 and body='y' order by id desc limit 1")
        for enabled in (False, True):
            code = compile_select(query, self.tables, indexes=enabled)
            self.assertEqual(list(run(code, self.tables)), [("y", 3)])

    def test_rank_limit_cannot_hide_a_matching_row(self):
        from pydb_vm.sql.compiler import compile_select
        from pydb_vm.vm.machine import run

        table = self.tables["t"]
        table.scores = lambda col, text: iter([(0, 2.0), (1, 1.0)])
        table.get = [(1, "a a"), (2, "a")].__getitem__
        base = "select id,score from t where match(body,'a')"
        code = compile_select(parse(base + " limit 1"), self.tables)
        self.assertEqual(code[0], ("BM25_SCORE", 0, "t", "body", "a", 1))
        filtered = parse(base + " and id=2 order by score desc limit 1")
        code = compile_select(filtered, self.tables)
        self.assertIsNone(code[0][-1])
        self.assertEqual(list(run(code, self.tables)), [(2, 1.0)])

    def test_pushdown_before_join(self):
        from pydb_vm.sql.compiler import compile_select
        from pydb_vm.vm.machine import run

        self.tables["t"].scan = lambda: enumerate([(1, "skip"), (2, "ok")])
        probes = []

        def seek(key, low, high):
            probes.append(low)
            return enumerate([(low, 0.0), (low, 1.5)])

        self.tables["u"].range = seek
        query = parse("select t.id, weight from t join u on u.id=t.id "
                      "where body='ok' and weight>1")
        code = compile_select(query, self.tables)
        self.assertEqual(list(run(code, self.tables)), [(2, 1.5)])
        self.assertEqual(probes, [2])

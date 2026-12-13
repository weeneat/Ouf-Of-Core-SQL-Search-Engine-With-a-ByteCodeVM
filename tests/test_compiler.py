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

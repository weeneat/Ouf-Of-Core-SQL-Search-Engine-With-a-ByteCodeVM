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

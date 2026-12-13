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

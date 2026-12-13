import unittest

from pydb_vm.sql.lexer import lex
from pydb_vm.sql import parser as p


class SqlTests(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(lex("X.y >= -.3E+2 AND z <> 'IT''s ☃';"),
                         ["x", ".", "y", ">=", "-.3e+2", "and", "z", "<>", "'IT''s ☃'", ";"])
        for bad in ("'open", "x #", "1foo", "1e+", "x ~ y"):
            with self.assertRaises(ValueError):
                lex(bad)

    def test_names(self):
        stream = p._Parser("A, B, c")
        self.assertEqual(stream.listed(stream.name), ("a", "b", "c"))
        with self.assertRaises(ValueError):
            p._Parser("from").name()

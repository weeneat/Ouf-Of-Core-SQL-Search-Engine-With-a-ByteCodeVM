import unittest

from pydb_vm.sql.lexer import lex


class SqlTests(unittest.TestCase):
    def test_tokens(self):
        self.assertEqual(lex("X.y >= -.3E+2 AND z <> 'IT''s ☃';"),
                         ["x", ".", "y", ">=", "-.3e+2", "and", "z", "<>", "'IT''s ☃'", ";"])
        for bad in ("'open", "x #", "1foo", "1e+", "x ~ y"):
            with self.assertRaises(ValueError):
                lex(bad)

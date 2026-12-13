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

    def test_create(self):
        self.assertEqual(p.parse("CREATE TABLE Logs (TS integer, ms REAL, msg text);"),
                         p.Create("logs", (("ts", "int"), ("ms", "float"), ("msg", "text"))))
        for bad in ("", "t()", "t(x bool)", "t(X int, x text)", "t(a int); drop table t"):
            with self.assertRaises(ValueError):
                p.parse("create table " + bad)

    def test_insert(self):
        self.assertEqual(p.parse("INSERT INTO Logs VALUES (-1, .2e2, 'It''s OK', '');"),
                         p.Insert("logs", (-1, 20.0, "It's OK", "")))
        for bad in ("", "x", "1e999", "3,", "1 + 2", "NULL"):
            with self.assertRaises(ValueError):
                p.parse(f"INSERT INTO logs VALUES ({bad})")

    def test_select(self):
        self.assertEqual(p.parse("EXPLAIN SELECT logs.ts, msg FROM Logs;"),
                         p.Select("logs", ("logs.ts", "msg"), explain=True))
        self.assertEqual(p.parse("select * from t"), p.Select("t", ("*",)))
        for bad in ("", "EXPLAIN", "SELECT FROM t", "select x, * from t"):
            with self.assertRaises(ValueError):
                p.parse(bad)

    def test_predicates(self):
        prefix = "select ts from logs where "
        sql = prefix + "ts BETWEEN 3 AND 9 AND ms <> .5 AND MATCH(msg, 'Core Dump')"
        self.assertEqual(p.parse(sql).predicates, (
            p.Predicate("ts", "between", 3, 9), p.Predicate("ms", "!=", 0.5),
            p.Predicate("msg", "match", "Core Dump")))
        for bad in ("ts between 1", "ts = 1 and", "ts == 1", "match(msg, 42)", "ts > x"):
            with self.assertRaises(ValueError):
                p.parse(prefix + bad)

    def test_join_order_limit(self):
        sql = ("EXPLAIN SELECT a.id, b.msg FROM a JOIN b ON a.id = b.id "
               "WHERE MATCH(b.msg, 'error') ORDER BY score DESC LIMIT 10")
        self.assertEqual(p.parse(sql), p.Select(
            "a", ("a.id", "b.msg"), (p.Predicate("b.msg", "match", "error"),),
            ("b", "a.id", "b.id"), ("score", True), 10, True))
        prefix = "select * from t "
        self.assertEqual(p.parse(prefix + "order by id asc").order, ("id", False))
        self.assertEqual(p.parse(prefix + "order by id limit 0").limit, 0)
        for bad in ("join b on x > y", "order x", "limit -1", "limit 0.5", "limit '5'"):
            with self.assertRaises(ValueError):
                p.parse(prefix + bad)

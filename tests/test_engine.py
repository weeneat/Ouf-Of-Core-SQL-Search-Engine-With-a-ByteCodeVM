from tempfile import TemporaryDirectory
import unittest

from pydb_vm.database import Database
from pydb_vm.sql.engine import execute


class EngineTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Database(folder.name + "/db", pool_capacity=4)
        self.sql("create table logs(ts int, cost float, body text)")
        for values in ("1, 2, 'test'", "2, 1, 'test test'", "3, 2.5, 'done'"):
            self.sql(f"insert into logs values ({values})")

    def sql(self, statement):
        return list(execute(self.db, statement))

    def test_reopened_queries(self):
        self.db = Database(self.db.path)
        self.assertEqual(self.sql("select * from logs where ts=3"), [(3, 2.5, "done")])
        self.assertEqual(self.sql("select ts from logs where match(body,'test') limit 1"), [(2,)])
        self.assertRaises(ValueError, self.sql, "select missing from logs")

    def test_explain_and_results(self):
        for condition, opcode in (("cost>1", "OPEN_CURSOR"), ("ts between 1 and 2", "SEEK_GE"),
                                  ("match(body,'test')", "BM25_SCORE")):
            sql = f"select ts from logs where {condition} limit 2"
            plan = self.sql("explain " + sql)
            self.assertEqual(plan[0][1], opcode)
            self.assertEqual([item[0] for item in plan], list(range(len(plan))))
            self.assertEqual(plan[-1][1], "JUMP")
        self.assertEqual(self.sql("select ts from logs where cost>1 order by ts"), [(1,), (3,)])
        self.assertEqual(self.sql("select ts from logs where ts between 1 and 2"), [(1,), (2,)])

    def test_join_in_snapshot(self):
        self.sql("create table owners(ts int, name text)")
        for row in ("1,'Ann'", "2,'Bob'", "2,'Cal'"):
            self.sql(f"insert into owners values ({row})")
        base = "from logs join owners on logs.ts=owners.ts"
        rows = self.sql(f"select logs.ts,name {base} where cost<2 order by name desc")
        self.assertEqual(rows, [(2, "Cal"), (2, "Bob")])
        ranked = self.sql(f"select name,score {base} where match(body,'test') and name!='Bob'")
        self.assertEqual([r[0] for r in ranked], ["Cal", "Ann"])
        self.assertGreater(ranked[0][1], ranked[1][1])
        self.assertRaises(ValueError, self.sql, "select ts " + base)
        self.assertRaises(ValueError, self.sql, "select * from logs join owners on ts=name")

    def test_sql_cli(self):
        import subprocess
        import sys

        cmd = [sys.executable, "-m", "pydb_vm"]
        subprocess.run(cmd + ["checkpoint", self.db.path], check=True)
        sql = cmd + ["sql", self.db.path]
        data = "select ts from logs where cost=1\nselect body from logs where ts=3\n"
        self.assertEqual(subprocess.check_output(sql, text=True, input=data), '[2]\n["done"]\n')
        result = subprocess.run(sql + ["select bad from logs"], capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn(b"unknown or ambiguous column", result.stderr)

    def test_raw_insert_cannot_skip_index_maintenance(self):
        import subprocess
        import sys

        for checkpoint in (False, True):
            if checkpoint:
                self.db.checkpoint()
            original = self.db.path.read_bytes()
            result = subprocess.run([sys.executable, "-m", "pydb_vm", "insert", self.db.path],
                                    input=b"0200000000000000\n", capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"separate unstamped heap", result.stderr)
            self.assertEqual(self.db.path.read_bytes(), original)
            self.assertEqual(self.sql("select ts from logs where ts=2"), [(2,)])

    def test_forced_join_scan_and_stored_score(self):
        self.sql("create table scores(ts int, score int)")
        self.sql("insert into scores values (2, 77)")
        sql = ("select scores.score, score from logs join scores on scores.ts=logs.ts "
               "where match(body,'test')")
        stored, ranked = self.sql(sql)[0]
        self.assertEqual(stored, 77)
        self.assertIsInstance(ranked, float)
        join = "select body from logs join scores on logs.ts=scores.ts"
        full = list(execute(self.db, "explain " + join, indexes=False))
        self.assertEqual(full[1][1], "NESTED_LOOP")
        self.assertEqual(list(execute(self.db, join, indexes=False)), self.sql(join))

    def test_readme_queries_after_checkpoint(self):
        db = Database(self.db.path.parent / "events.db")
        for statement in ("CREATE TABLE logs (ts INT, cost FLOAT, body TEXT)",
                          "INSERT INTO logs VALUES (101, 0.1, 'mirror online')",
                          "INSERT INTO logs VALUES (140, 2.3, 'mirror outage outage')",
                          "INSERT INTO logs VALUES (205, 1.2, 'outage resolved')"):
            list(execute(db, statement))
        db.checkpoint()
        query = "SELECT ts FROM logs WHERE MATCH(body,'outage') ORDER BY score DESC LIMIT 1"
        self.assertEqual(list(execute(db, query)), [(140,)])
        explain = "EXPLAIN SELECT ts FROM logs WHERE ts BETWEEN 100 AND 200"
        self.assertEqual(next(execute(db, explain)), (0, "SEEK_GE", 0, "logs", "ts", 100, 200))

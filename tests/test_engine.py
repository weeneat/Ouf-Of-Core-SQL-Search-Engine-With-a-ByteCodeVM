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

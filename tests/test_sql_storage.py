import struct
import unittest

from pydb_vm.sql.row import encode


COLUMNS = (("ts", "int"), ("cost", "float"), ("body", "text"))


class SQLRows(unittest.TestCase):
    def test_encode(self):
        raw = encode(COLUMNS, (-24, 1, "café"))
        self.assertEqual(raw, struct.pack("<qdI", -24, 1.0, 5) + "café".encode())
        for bad in [(1,), (True, 0, "a"), (2**63, 0, "a"), (0, float("inf"), "a"),
                    (0, 10**500, "a"), (0, 1.0, b"a")]:
            with self.assertRaises(ValueError):
                encode(COLUMNS, bad)

    def test_decode(self):
        from pydb_vm.sql.row import decode

        values = (-2**63, -0.75, "x☃")
        raw = encode(COLUMNS, values)
        self.assertEqual(decode(COLUMNS, raw), values)
        for end in range(len(raw)):
            with self.assertRaises(ValueError):
                decode(COLUMNS, raw[:end])
        for bad in [raw + b"x", raw[:-1] + b"\xff", struct.pack("<qdI", 0, float("nan"), 0)]:
            with self.assertRaises(ValueError):
                decode(COLUMNS, bad)


class SQLTables(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pydb_vm.database import Database

        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Database(folder.name + "/db", pool_capacity=2)

    def test_bad_catalog(self):
        from pydb_vm.sql.storage import Heap, _find, _validate

        with self.db.transaction() as tx:
            Heap.create(tx)
            self.assertRaises(ValueError, _find, tx, "logs")
        for columns in [(), COLUMNS * 2, (("x", "bool"),), (("", "int"),)]:
            self.assertRaises(ValueError, _validate, "logs", columns)

    def test_catalog_roundtrip(self):
        from pydb_vm.sql.storage import Table

        with self.db.transaction() as tx:
            Table.create(tx, "logs", COLUMNS)
            Table.create(tx, "other", (("x", "float"),))
            self.assertRaises(ValueError, Table.create, tx, "logs", COLUMNS)
        self.db.checkpoint()
        with self.db.snapshot() as view:
            self.assertRaises(ValueError, Table.open, view, "missing")
            logs = Table.open(view, "logs")
            self.assertEqual(logs.columns, COLUMNS)
            self.assertEqual(logs.indexes.keys(), {"ts", "body"})
            self.assertEqual(Table.open(view, "other").indexes, {})

    def test_rows(self):
        from pydb_vm.sql.storage import Table

        rows = [(5, 2.5, "café"), (-4, 0.0, "long " * 3000)]
        with self.db.transaction() as tx:
            logs = Table.create(tx, "logs", COLUMNS)
            self.assertRaises(ValueError, logs.insert, (5,))
            rids = [logs.insert(row) for row in rows]
        with self.db.snapshot() as snapshot:
            logs = Table.open(snapshot, "logs")
            self.assertEqual(list(logs.scan()), list(zip(rids, rows)))
            self.assertEqual([logs.get(rid) for rid in rids], rows)

    def test_column_indexes(self):
        from pydb_vm.sql.storage import Table

        with self.db.transaction() as tx:
            logs = Table.create(tx, "logs", COLUMNS)
            ids = [logs.insert(row) for row in [(4, 2, "sky"), (4, 1, "snow"), (1, 3, "sky")]]
        with self.db.snapshot() as view:
            logs = Table.open(view, "logs")
            self.assertEqual([rid for rid, _ in logs.range("ts", 4, 5)], ids[:2])
            self.assertEqual([rid for rid, _ in logs.scores("body", "sky")], ids[::2])
            self.assertEqual(logs.rank("body", "sky", 1)[0][0], ids[0])
            self.assertRaises(ValueError, logs.rank, "cost", "x", 1)
            self.assertRaises(ValueError, list, logs.range("body", 4, 5))

    def test_failed_text_write_aborts_heap_and_integer_index(self):
        from unittest.mock import patch
        from pydb_vm.sql.storage import Table, TextIndex

        with self.db.transaction() as tx:
            Table.create(tx, "logs", COLUMNS)
        with self.assertRaisesRegex(RuntimeError, "staging failed"):
            with self.db.transaction() as tx:
                logs = Table.open(tx, "logs")
                with patch.object(TextIndex, "add", side_effect=OSError):
                    self.assertRaises(OSError, logs.insert, (1, 0, "failed"))
        with self.db.snapshot() as view:
            logs = Table.open(view, "logs")
            self.assertEqual(list(logs.scan()), [])
            self.assertEqual(list(logs.range("ts", 1, 1)), [])
            self.assertEqual(logs.rank("body", "failed", 1), [])

    def test_indexes_share_snapshot(self):
        from pydb_vm.sql.storage import Table

        with self.db.transaction() as tx:
            Table.create(tx, "logs", COLUMNS)
        with self.db.snapshot() as before:
            old = Table.open(before, "logs")
            with self.db.transaction() as tx:
                rid = Table.open(tx, "logs").insert((7, 0, "ready"))
            self.assertEqual(list(old.range("ts", 7, 7)), [])
            self.assertEqual(old.rank("body", "ready", 1), [])
            with self.db.snapshot() as after:
                new = Table.open(after, "logs")
                self.assertEqual(list(new.range("ts", 7, 7)), [(rid, (7, 0.0, "ready"))])
                self.assertEqual(new.rank("body", "ready", 1)[0][0], rid)

    def test_scan_matches_rank(self):
        from bench.reference import reference
        from pydb_vm.sql.storage import Table

        with self.db.transaction() as tx:
            table = Table.create(tx, "docs", COLUMNS)
            for text in ("snow", "", "snow", "tea tea", "tea snow", "☃"):
                table.insert((1, 0, text))
            for query in ("Tea tea snow", "snow", "lost", ""):
                self.assertEqual(reference(table, "body", query, 2), table.rank("body", query, 2))

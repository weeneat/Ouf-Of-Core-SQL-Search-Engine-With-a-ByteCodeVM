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

from types import SimpleNamespace
import unittest

from pydb_vm.vm.machine import run


class MachineTests(unittest.TestCase):
    def setUp(self):
        self.rows = [(3, "blue"), (1, "red"), (2, "blue")]
        self.table = SimpleNamespace(scan=lambda: enumerate(self.rows))
        self.tables = {"t": self.table}
        self.loop = [("NEXT", 0, 1), ("COLUMN", 2, 1, 0), ("YIELD_ROW", 2)]

    def test_scan_projects_one_register(self):
        code = [("OPEN_CURSOR", 0, "t"), *self.loop, ("JUMP", 1)]
        self.assertEqual(list(run(code, self.tables)), [(3,), (1,), (2,)])
        self.assertRaises(ValueError, list, run([("TYPO",)], self.tables))

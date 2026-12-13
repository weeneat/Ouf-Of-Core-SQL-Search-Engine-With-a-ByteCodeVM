from operator import itemgetter
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pydb_vm.vm import sort


class SortTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.key = itemgetter(0)

    def test_merge(self):
        paths = [self.root / "a", self.root / "b"]
        rows = [(3, 0.5, "a\n雪"), (1, -0.0, None), (3, 2**63 - 1, "b"), (0, 0, "")]
        sort._write(paths[0], rows[:2])
        sort._write(paths[1], rows[2:])
        self.assertEqual(list(sort._merge(paths, self.key, True)),
                         sorted(rows, key=self.key, reverse=True))

    def test_multiple_passes(self):
        count = sort.FAN_IN ** 2 + 1
        rows = [(i % 3, i) for i in range(count)]
        for descending in (True, False):
            for i, row in enumerate(rows):
                sort._write(self.root / str(i), [row])
            result = sort._passes(self.root, count, self.key, descending)
            self.assertEqual(list(result), sorted(rows, key=self.key, reverse=descending))
            self.assertLessEqual(len(list(self.root.iterdir())), sort.FAN_IN)

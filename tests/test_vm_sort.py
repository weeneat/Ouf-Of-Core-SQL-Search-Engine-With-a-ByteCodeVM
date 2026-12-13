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

    def test_spill_and_close(self):
        from unittest.mock import patch

        rows = [(i % 4, i) for i in range(25)]
        with patch.object(sort, "RUN_BYTES", 1):
            result = sort._external(iter(rows), self.key, False, self.root)
            self.assertEqual(next(result), (0, 0))
            self.assertTrue(list(self.root.iterdir()))
            result.close()
            self.assertEqual(list(self.root.iterdir()), [])
            complete = sort._external(iter(rows), self.key, False, self.root)
            self.assertEqual(list(complete), sorted(rows, key=self.key))
            self.assertEqual(list(self.root.iterdir()), [])

    def test_limits(self):
        from unittest.mock import patch

        rows = [(i, i % 3) for i in range(50)]
        for descending in (True, False):
            expected = sorted(rows, key=itemgetter(1), reverse=descending)
            for n in (0, 1, 8, 16, 17, 999, 2**80, None):
                result = sort.ordered(iter(rows), 1, descending, n)
                self.assertEqual(list(result), expected[:n])
            with patch.object(sort, "RUN_BYTES", 1):
                result = sort.ordered(iter(rows), 1, descending, 17, directory=self.root)
                self.assertEqual(list(result), expected[:17])
                self.assertEqual(list(self.root.iterdir()), [])
        self.assertRaises(ValueError, list, sort.ordered([], 0, False, -1))
        self.assertEqual(list(sort.ordered([], 0, False, None)), [])

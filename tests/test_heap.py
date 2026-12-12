from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pydb_vm.io_layer.heap import append_record
from pydb_vm.io_layer.page import read_record
from pydb_vm.io_layer.pager import open_page_file, page_count, read_page


class HeapTests(unittest.TestCase):
    def test_append_reopens_and_moves_to_next_page(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "heap"
            with open_page_file(path, writable=True) as fd:
                self.assertEqual(append_record(fd, b"cat"), (0, 0))
                self.assertEqual(append_record(fd, b""), (0, 1))
                self.assertEqual(append_record(fd, bytes(4076)), (1, 0))
            with open_page_file(path) as fd:
                self.assertEqual(page_count(fd), 2)
                self.assertEqual(read_record(read_page(fd, 0), 0), b"cat")

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pydb_vm.io_layer.heap import append_record, scan_records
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

    def test_scan_order_after_reopen_and_corrupt_page(self):
        records = [b"\xff\x00", b"", b"z" * 4076, b"last"]
        with TemporaryDirectory() as directory:
            path = Path(directory) / "heap"
            with open_page_file(path, writable=True) as fd:
                self.assertEqual(list(scan_records(fd)), [])
                for payload in records:
                    append_record(fd, payload)
            with open_page_file(path) as fd:
                self.assertEqual(list(scan_records(fd)), records)
            with path.open("r+b") as stream:
                stream.seek(4096)
                stream.write(bytes(4))
            with open_page_file(path) as fd:
                rows = scan_records(fd)
                self.assertEqual(next(rows), records[0])
                self.assertEqual(next(rows), records[1])
                with self.assertRaises(ValueError):
                    next(rows)

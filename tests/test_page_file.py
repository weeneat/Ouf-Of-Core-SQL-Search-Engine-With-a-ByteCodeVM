import fcntl
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pydb_vm.io_layer.page import empty_page
from pydb_vm.io_layer.pager import open_page_file, read_page, write_page


class PageFileTests(unittest.TestCase):
    def test_writer_excludes_writers_and_allows_readers(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "database"
            page = empty_page(0)
            with open_page_file(path, writable=True) as writer:
                write_page(writer, 0, page)
                with open_page_file(path) as reader:
                    self.assertEqual(read_page(reader, 0), page)
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(reader, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.assertRaises(OSError):
                os.fstat(writer)
            with open_page_file(path, writable=True) as reopened:
                self.assertEqual(read_page(reopened, 0), page)

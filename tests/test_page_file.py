import fcntl
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pydb_vm.io_layer.page import empty_page
from pydb_vm.io_layer.pager import allocate_page, open_page_file, page_count, read_page, write_page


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

    def test_allocate_after_reopen_and_reject_torn_tail(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "database"
            for page_id in (0, 1):
                with open_page_file(path, writable=True) as fd:
                    self.assertEqual(allocate_page(fd), page_id)
                    self.assertEqual(read_page(fd, page_id), empty_page(page_id))
            with open_page_file(path, writable=True) as fd:
                self.assertEqual(page_count(fd), 2)
                os.pwrite(fd, b"x", 8192)
                with self.assertRaises(ValueError):
                    allocate_page(fd)
                self.assertEqual(os.fstat(fd).st_size, 8193)

    def test_partial_append_is_rolled_back(self):
        with TemporaryDirectory() as directory:
            with open_page_file(Path(directory) / "db", writable=True) as fd:
                allocate_page(fd)
                def fail_after_prefix(target, page_id, page):
                    os.pwrite(target, page[:64], page_id * 4096)
                    raise OSError("simulated write failure")
                with patch("pydb_vm.io_layer.pager.write_page", fail_after_prefix):
                    with self.assertRaises(OSError):
                        allocate_page(fd)
                self.assertEqual(page_count(fd), 1)
                self.assertEqual(read_page(fd, 0), empty_page(0))

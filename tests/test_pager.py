import os
from tempfile import TemporaryFile
import unittest
from unittest.mock import call, patch

from pydb_vm.io_layer.pager import read_page, write_page


class PagerTests(unittest.TestCase):
    def test_positional_read_and_truncation(self):
        with TemporaryFile() as stream:
            stream.write(b"a" * 4096 + b"b" * 4096 + b"x")
            stream.seek(17)
            self.assertEqual(read_page(stream.fileno(), 1), bytearray(b"b" * 4096))
            self.assertEqual(os.lseek(stream.fileno(), 0, os.SEEK_CUR), 17)
            with self.assertRaises(EOFError):
                read_page(stream.fileno(), 2)

    def test_interrupted_and_short_read(self):
        replies = [InterruptedError(), b"abc", bytes(4093)]
        with patch("os.pread", side_effect=replies) as pread:
            self.assertEqual(read_page(5, 2), b"abc" + bytes(4093))
        self.assertEqual(pread.call_args_list, [call(5, 4096, 8192)] * 2 + [call(5, 4093, 8195)])

    def test_positional_write_preserves_neighbors(self):
        with TemporaryFile() as stream:
            stream.write(b"a" * 12288)
            stream.seek(17)
            write_page(stream.fileno(), 1, bytearray(b"b" * 4096))
            self.assertEqual(os.lseek(stream.fileno(), 0, os.SEEK_CUR), 17)
            stream.seek(0)
            self.assertEqual(stream.read(), b"a" * 4096 + b"b" * 4096 + b"a" * 4096)

    def test_interrupted_and_short_write(self):
        page = b"abc" + bytes(4093)
        with patch("os.pwrite", side_effect=[InterruptedError(), 3, 4093]) as pwrite:
            write_page(7, 1, page)
        self.assertEqual(pwrite.call_args_list, [call(7, page, 4096)] * 2 + [call(7, page[3:], 4099)])

    def test_write_rejects_wrong_size_or_no_progress(self):
        with patch("os.pwrite", return_value=0) as pwrite:
            with self.assertRaises(ValueError):
                write_page(7, 0, b"x")
            pwrite.assert_not_called()
            with self.assertRaises(OSError):
                write_page(7, 0, bytes(4096))

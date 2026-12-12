import os
from tempfile import TemporaryFile
import unittest
from unittest.mock import call, patch

from pydb_vm.io_layer.pager import read_page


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

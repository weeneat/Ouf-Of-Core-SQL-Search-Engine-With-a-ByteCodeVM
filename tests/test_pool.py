import tempfile
import unittest
from unittest.mock import patch

from pydb_vm.buffer.pool import BufferPool
from pydb_vm.io_layer.pager import read_page, write_page
from pydb_vm.io_layer.page import empty_page


class PoolTests(unittest.TestCase):
    @patch("pydb_vm.buffer.pool.read_page", return_value=bytearray(4096))
    def test_nested_pins_release_after_exception(self, read):
        pool = BufferPool(5, 1)
        with pool.pin(0) as outer, self.assertRaises(ValueError):
            with pool.pin(0) as inner:
                self.assertIs(outer.obj, inner.obj)
                raise ValueError("cancel read")
        self.assertEqual(pool.frames[0].pins, 0)
        read.assert_called_once_with(5, 0)

    @patch("pydb_vm.buffer.pool.read_page", side_effect=lambda fd, key: bytearray(4096))
    def test_lru2_and_pinned_victims(self, read):
        pool = BufferPool(5, 2)
        for key in (0, 0, 1, 2):
            with pool.pin(key):
                pass
        self.assertEqual(set(pool.frames), {0, 2})
        with pool.pin(2), pool.pin(0):
            with self.assertRaises(BufferError), pool.pin(3):
                pass
        with pool.pin(3):
            self.assertEqual(set(pool.frames), {2, 3})
        read.side_effect = OSError("unreadable")
        with self.assertRaises(OSError), pool.pin(4):
            pass
        self.assertEqual(set(pool.frames), {2, 3})

    def test_dirty_eviction_and_explicit_flush(self):
        with tempfile.TemporaryFile() as file:
            fd = file.fileno()
            for key in (0, 1):
                write_page(fd, key, empty_page(key))
            pool = BufferPool(fd, 1)
            with pool.pin(0, write=True) as page:
                page[-1] = 42
                with self.assertRaises(BufferError):
                    pool.flush()
            with pool.pin(1, write=True) as page:
                page[-1] = 99
            self.assertEqual(read_page(fd, 0)[-1], 42)
            pool.flush()
            self.assertEqual(read_page(fd, 1)[-1], 99)

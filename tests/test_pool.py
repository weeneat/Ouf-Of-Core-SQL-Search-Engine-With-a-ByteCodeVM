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

    @patch("pydb_vm.buffer.pool.write_page")
    @patch("pydb_vm.buffer.pool.read_page", side_effect=lambda fd, key: empty_page(key))
    def test_wal_and_page_write_failures_preserve_dirty_victim(self, read, write):
        calls = []

        def wal_barrier(key, image):
            self.assertTrue(image.readonly)
            calls.append(("wal", key, image[-1]))
            if len(calls) == 1:
                raise OSError("log sync failed")

        def page_write(fd, key, image):
            calls.append(("page", key, image[-1]))
            if len(calls) == 3:
                raise OSError("page write failed")

        write.side_effect = page_write
        pool = BufferPool(5, 1, before_write=wal_barrier)
        with pool.pin(0, write=True) as page:
            page[-1] = 42
        for _ in range(2):
            with self.assertRaises(OSError), pool.pin(1):
                pass
            self.assertEqual(set(pool.frames), {0})
            self.assertTrue(pool.frames[0].dirty)
        with pool.pin(1):
            pass
        self.assertEqual(calls, [("wal", 0, 42), ("wal", 0, 42), ("page", 0, 42),
                                 ("wal", 0, 42), ("page", 0, 42)])

    @patch("pydb_vm.buffer.pool.read_page", side_effect=lambda fd, key: empty_page(key))
    def test_oldest_unpinned_single_touch_frame_goes_first(self, read):
        pool = BufferPool(5, 3)
        with pool.pin(0):
            for key in (1, 2, 3, 4):
                with pool.pin(key):
                    pass
            self.assertEqual(set(pool.frames), {0, 3, 4})
        with pool.pin(5):
            self.assertEqual(set(pool.frames), {3, 4, 5})

    @patch("pydb_vm.buffer.pool.read_page", side_effect=lambda fd, key: empty_page(key))
    def test_successful_requests_account_for_hits_misses_and_evictions(self, read):
        pool = BufferPool(5, 2)
        for key in (0, 0, 1, 2, 0):
            with pool.pin(key):
                pass
        read.side_effect = EOFError("no fourth page")
        with self.assertRaises(EOFError), pool.pin(3):
            pass
        self.assertEqual((pool.hits, pool.misses, pool.evictions, pool.peak_frames),
                         (2, 3, 1, 2))

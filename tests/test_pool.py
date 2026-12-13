import unittest
from unittest.mock import patch

from pydb_vm.buffer.pool import BufferPool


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

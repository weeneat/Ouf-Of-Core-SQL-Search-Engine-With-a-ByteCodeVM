import unittest

from pydb_vm.io_layer.page import empty_page


class EmptyPageTests(unittest.TestCase):
    def test_binary_layout(self):
        header = bytes.fromhex("78 56 34 12  00 00 00 00 00 00 00 00  00 10  00 00")
        self.assertEqual(empty_page(0x12345678), header + bytes(4080))

    def test_page_id_bounds(self):
        for valid in (0, 2**32 - 1):
            self.assertEqual(int.from_bytes(empty_page(valid)[:4], "little"), valid)
        for invalid in (-1, 2**32):
            with self.assertRaises(ValueError):
                empty_page(invalid)

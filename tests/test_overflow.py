import unittest

from pydb_vm.io_layer.overflow import CAPACITY, overflow_page, read_chunk


class OverflowTests(unittest.TestCase):
    def test_chunk_links_and_boundaries(self):
        data = bytes(CAPACITY)
        self.assertEqual(read_chunk(overflow_page(0, 1, data), 0), (1, data))
        self.assertEqual(read_chunk(overflow_page(1, None, b"x"), 1), (None, b"x"))
        for page_id, link, payload in ((1, 1, data), (1, 0, b"x"), (1, None, b"")):
            with self.assertRaises(ValueError):
                overflow_page(page_id, link, payload)
        with self.assertRaises(ValueError):
            read_chunk(overflow_page(1, None, b"x"), 2)

import unittest

from pydb_vm.io_layer.overflow import CAPACITY, chain_chunks, overflow_page, read_chunk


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

    def test_chain_rejects_cycles_missing_pages_and_length_mismatches(self):
        data = b"x" * CAPACITY
        pages = [overflow_page(0, 1, data), overflow_page(1, None, b"y")]
        def chunks(total):
            return b"".join(chain_chunks(0, total, pages.__getitem__, len(pages)))
        self.assertEqual(chunks(CAPACITY + 1), data + b"y")
        for total in (CAPACITY, CAPACITY + 2, 100 * CAPACITY):
            with self.assertRaises(ValueError):
                chunks(total)
        pages[0] = overflow_page(0, 7, data)
        with self.assertRaises(ValueError):
            chunks(CAPACITY + 1)
        pages[:] = [overflow_page(0, 1, data), overflow_page(1, 0, data),
                    overflow_page(2, None, b"z")]
        with self.assertRaisesRegex(ValueError, "cyclic"):
            chunks(CAPACITY * 2 + 1)

import unittest

from pydb_vm.io_layer.page import empty_page, read_page_header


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


class ReadPageHeaderTests(unittest.TestCase):
    def test_reads_new_page(self):
        header = read_page_header(empty_page(513))
        self.assertEqual(header.page_id, 513)
        self.assertEqual(header.lsn, 0)
        self.assertEqual(header.record_start, 4096)
        self.assertEqual(header.slot_count, 0)

    def test_reads_full_page_with_one_record(self):
        # Directory ends at 20. Record occupies [20, 4096), an exact fit.
        header = bytes.fromhex("01 02 00 00  01 00 00 00 01 00 00 00  14 00  01 00")
        slot = bytes.fromhex("14 00  ec 0f")
        page = header + slot + bytes(4076)
        self.assertEqual(read_page_header(page), (513, 2**32 + 1, 20, 1))

    def test_requires_exactly_one_page(self):
        for length in (0, 16, 4095, 4097):
            with self.subTest(length=length), self.assertRaises(ValueError):
                read_page_header(bytes(length))

    def test_rejects_impossible_region_boundaries(self):
        for start, count in (
            (4097, 0),  # Record area starts outside the page.
            (15, 0),    # Record area overlaps the fixed header.
            (19, 1),    # First slot overlaps the record area by one byte.
            (4096, 1021),  # Directory alone would extend past the page.
        ):
            with self.subTest(start=start, count=count):
                page = empty_page(513)
                page[12:14] = start.to_bytes(2, "little")
                page[14:16] = count.to_bytes(2, "little")
                with self.assertRaises(ValueError):
                    read_page_header(page)

import unittest

from pydb_vm.io_layer.page import empty_page, insert_record, read_page_header, read_record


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


class InsertRecordTests(unittest.TestCase):
    def test_two_inserts_preserve_records_and_page_identity(self):
        page = empty_page(513)
        lsn = 2**32 + 1
        page[4:12] = lsn.to_bytes(8, "little")

        self.assertEqual(insert_record(page, b"cat"), 0)
        self.assertEqual(insert_record(page, b"\x00\xff"), 1)
        self.assertEqual(read_page_header(page), (513, lsn, 4091, 2))
        # Slot 0 points to [4093, 4096). Slot 1 points to [4091, 4093).
        self.assertEqual(page[16:24], bytes.fromhex("fd 0f 03 00  fb 0f 02 00"))
        self.assertEqual(page[4091:], b"\x00\xffcat")

    def test_record_and_slot_exactly_fill_page(self):
        page = empty_page(7)
        payload = b"x" * 4076
        self.assertEqual(insert_record(page, payload), 0)
        self.assertEqual(read_page_header(page), (7, 0, 20, 1))
        self.assertEqual(page[16:20], bytes.fromhex("14 00 ec 0f"))
        self.assertEqual(page[20:], payload)

    def test_empty_record_still_occupies_a_slot(self):
        page = empty_page(0)
        self.assertEqual(insert_record(page, b""), 0)
        self.assertEqual(read_page_header(page), (0, 0, 4096, 1))
        self.assertEqual(page[16:20], bytes.fromhex("00 10 00 00"))

    def test_one_byte_short_preserves_every_byte(self):
        page = empty_page(0)
        insert_record(page, b"kept")
        before = bytes(page)
        # 4072 bytes remain. A 4069-byte record and its slot need 4073.
        with self.assertRaises(ValueError):
            insert_record(page, b"x" * 4069)
        self.assertEqual(page, before)

    def test_invalid_header_preserves_every_byte(self):
        page = empty_page(0)
        page[12:14] = (4097).to_bytes(2, "little")
        before = bytes(page)
        with self.assertRaises(ValueError):
            insert_record(page, b"x")
        self.assertEqual(page, before)


class ReadRecordTests(unittest.TestCase):
    def test_returns_an_immutable_copy_for_each_slot(self):
        page = empty_page(513)
        for payload in (b"", b"cat", b"\x00\xff"):
            insert_record(page, payload)
        self.assertEqual(read_record(bytes(page), 0), b"")
        saved = read_record(page, 1)
        self.assertIsInstance(saved, bytes)
        page[-3:] = b"dog"
        self.assertEqual(saved, b"cat")
        self.assertEqual(read_record(page, 2), b"\x00\xff")

    def test_rejects_absent_slots_and_corrupt_bounds(self):
        page = empty_page(0)
        insert_record(page, b"x")
        for number in (-1, 1):
            with self.subTest(number=number), self.assertRaises(IndexError):
                read_record(page, number)
        for offset, length in ((4094, 1), (4095, 2), (4097, 0)):
            page[16:20] = offset.to_bytes(2, "little") + length.to_bytes(2, "little")
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                read_record(page, 0)
        with self.assertRaises(ValueError):
            read_record(page[:-1], 0)

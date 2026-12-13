import unittest
from types import SimpleNamespace

from pydb_vm.io_layer.heap_row import DEAD, INLINE, RAW, VERSION, entry, put, row_at, tombstone
from pydb_vm.io_layer.page import empty_page, insert_record


class RowEnvelopeTests(unittest.TestCase):
    def test_legacy_and_typed_rows_share_a_page(self):
        page = empty_page(0)
        for raw in (b"", b"OVF1", VERSION.pack(3, 4)):
            slot = insert_record(page, raw)
            self.assertEqual(entry(page, slot), (RAW, raw))
        data = VERSION.pack(2, 0) + b"OVF1"
        slot = put(page, INLINE, data)
        self.assertEqual(entry(page, slot), (INLINE, data))

    def test_visibility_uses_birth_and_death_lsns(self):
        page = empty_page(0)
        slot = put(page, INLINE, VERSION.pack(2, 7) + b"visible")
        for age, wanted in ((1, None), (2, b"visible"), (6, b"visible"), (7, None)):
            with self.subTest(age=age):
                self.assertEqual(row_at(SimpleNamespace(lsn=age), page, slot), wanted)
        own_write = SimpleNamespace(lsn=1, txid=2)
        self.assertEqual(row_at(own_write, page, slot), b"visible")

    def test_compaction_retains_slot_numbers_and_death_version(self):
        page = empty_page(0)
        put(page, INLINE, VERSION.pack(2, 0) + b"x" * 1000)
        put(page, RAW, b"keep")
        compact = tombstone(page, 0, 7)
        self.assertEqual(entry(compact, 0), (DEAD, VERSION.pack(2, 7)))
        self.assertEqual(entry(compact, 1), (RAW, b"keep"))
        self.assertIsNone(row_at(SimpleNamespace(lsn=7), compact, 0))

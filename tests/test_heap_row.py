import unittest

from pydb_vm.io_layer.heap_row import INLINE, RAW, VERSION, entry, put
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

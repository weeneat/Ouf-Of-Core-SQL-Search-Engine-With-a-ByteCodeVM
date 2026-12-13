from tempfile import TemporaryFile
import unittest

from pydb_vm.io_layer.page import empty_page
from pydb_vm.io_layer.snapshot import Snapshot
from pydb_vm.io_layer.wal import WalWriter


class SnapshotTests(unittest.TestCase):
    def test_old_prefix_retains_the_old_image(self):
        with TemporaryFile() as db, TemporaryFile() as wal, TemporaryFile() as index:
            writer = WalWriter(wal.fileno())
            writer.commit([(0, empty_page(0))])
            end = writer.end
            writer.commit([(0, empty_page(0)), (1, empty_page(1))])
            view = Snapshot(db.fileno(), wal.fileno(), index.fileno(), end)
            self.assertEqual((view.lsn, view.page_count, view.read(0)[4]), (2, 1, 1))

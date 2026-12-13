from tempfile import TemporaryFile
import unittest

from pydb_vm.io_layer.page import empty_page
from pydb_vm.io_layer.snapshot import Snapshot, Transaction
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

    def test_staged_rewrites_replace_one_private_image(self):
        with TemporaryFile() as db, TemporaryFile() as wal, TemporaryFile() as index:
            writer = WalWriter(wal.fileno())
            writer.commit([(0, empty_page(0))])
            view = Snapshot(db.fileno(), wal.fileno(), index.fileno(), writer.end)
            with TemporaryFile() as staged, TemporaryFile() as mapping:
                tx = Transaction(view, staged.fileno(), mapping.fileno())
                for value in (30, 31):
                    page = tx.read(0)
                    page[-1] = value
                    tx.write(0, page)
                self.assertEqual((tx.read(0)[-1], tx.end, view.read(0)[-1]), (31, 4096, 0))

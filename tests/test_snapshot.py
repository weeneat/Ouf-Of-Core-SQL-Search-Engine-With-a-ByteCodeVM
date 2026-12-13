from tempfile import TemporaryDirectory, TemporaryFile
from pathlib import Path
import unittest

from pydb_vm.database import Database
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

    def test_new_page_images_stream_into_one_wal_transaction(self):
        with TemporaryFile() as db, TemporaryFile() as wal, TemporaryFile() as index:
            base = Snapshot(db.fileno(), wal.fileno(), index.fileno(), 0)
            with TemporaryFile() as staged, TemporaryFile() as mapping:
                tx = Transaction(base, staged.fileno(), mapping.fileno())
                self.assertEqual([tx.allocate(), tx.allocate()], [0, 1])
                writer = WalWriter(wal.fileno())
                self.assertEqual(writer.commit(tx.images()), 3)
            view = Snapshot(db.fileno(), wal.fileno(), index.fileno(), writer.end)
            self.assertEqual((view.page_count, view.read(1)[4]), (2, 2))

    def test_reads_legacy_pages_without_wal(self):
        with TemporaryDirectory() as directory:
            path = Path(directory, "data")
            path.write_bytes(empty_page(0))
            with Database(path).snapshot() as view:
                self.assertEqual(view.read(0), empty_page(0))

    def test_snapshot_spans_writer_and_abort_has_no_visible_pages(self):
        with TemporaryDirectory() as directory:
            database = Database(Path(directory, "data"))
            with database.transaction() as tx:
                self.assertEqual(tx.allocate(), 0)
            with database.snapshot() as old:
                with database.transaction() as tx:
                    page = tx.read(0)
                    page[-1] = 97
                    tx.write(0, page)
                    tx.allocate()
                self.assertEqual((old.page_count, old.read(0)[-1]), (1, 0))
            with self.assertRaises(ValueError), database.transaction() as tx:
                tx.allocate()
                raise ValueError("abort")
            self.assertEqual(database.checkpoint(), 5)
            with database.snapshot() as new:
                self.assertEqual((new.page_count, new.read(0)[-1]), (2, 97))

    def test_tiny_pool_reuses_snapshots_without_sharing_mutable_bytes(self):
        with TemporaryDirectory() as directory:
            database = Database(Path(directory, "db"), pool_capacity=1)
            with database.transaction() as tx:
                tx.allocate()
                tx.allocate()
            with database.snapshot() as snap:
                snap.read(0)[-1] = 42
                self.assertEqual(snap.read(0)[-1], 0)
                snap.read(1)
                snap.read(0)
            with database.snapshot() as same:
                same.read(0)
            pool = database.pool
            self.assertEqual((pool.hits, pool.misses, pool.evictions, pool.peak_frames), (2, 3, 2, 1))

    def test_wal_lock_covers_prefix_selection_and_tail_repair(self):
        import fcntl
        from unittest.mock import patch

        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            db.log.touch()
            with db.log.open("rb") as probe:
                def guarded(constructor, mode):
                    def build(*args):
                        with self.assertRaises(BlockingIOError):
                            fcntl.flock(probe, mode | fcntl.LOCK_NB)
                        return constructor(*args)
                    return build

                reader = guarded(Snapshot, fcntl.LOCK_EX)
                writer = guarded(WalWriter, fcntl.LOCK_SH)
                with patch("pydb_vm.database.Snapshot", reader):
                    with patch("pydb_vm.io_layer.wal.WalWriter", writer):
                        with db.transaction() as tx:
                            tx.allocate()
                    with db.snapshot() as view:
                        fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        self.assertEqual(view.page_count, 1)

    def test_lost_wal_cannot_hide_checkpointed_versions(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            with db.transaction() as tx:
                tx.allocate()
            db.checkpoint()
            db.log.unlink()
            for method in (db.snapshot, db.transaction):
                with self.assertRaisesRegex(ValueError, "missing or stale WAL"):
                    with method():
                        self.fail("view opened with a lost anchor")

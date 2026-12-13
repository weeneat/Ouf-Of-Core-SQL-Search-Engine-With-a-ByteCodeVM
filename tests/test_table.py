from pydb_vm.database import Database
from pydb_vm.io_layer.table import DIRECTORY, END, ROOT, Heap, directory_fields, directory_page
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest


class TableTests(unittest.TestCase):
    def test_empty_root_reopens(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            with db.transaction() as tx:
                root = Heap.create(tx).root
            with db.snapshot() as view:
                self.assertEqual(next(Heap(view, root).directories())[2], 0)


class DirectoryTests(unittest.TestCase):
    def test_directory_fields_and_invalid_links(self):
        page = directory_page(1, ROOT)
        self.assertEqual(directory_fields(page, 1, ROOT, 3), (END, END, 0))
        DIRECTORY.pack_into(page, 0, 1, 0, ROOT, 1, END, 0)
        with self.assertRaises(ValueError):
            directory_fields(page, 1, ROOT, 3)

    def test_free_space_map_tracks_exact_fit_and_new_page(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            with db.transaction() as tx:
                heap = Heap.create(tx)
                self.assertEqual(heap._store_entry(0, b"a" * 4071), (1, 0))
                self.assertEqual(heap._store_entry(0, b"bb"), (2, 0))
                self.assertEqual(heap._store_entry(0, b"c"), (1, 1))

    def test_inline_rows_survive_abort_and_reopen(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            with db.transaction() as tx:
                heap = Heap.create(tx)
                root = heap.root
                rid = heap.append(b"\x00OVF1")
                self.assertEqual(list(heap.scan()), [(rid, b"\x00OVF1")])
            with self.assertRaises(ValueError), db.transaction() as tx:
                Heap(tx, root).append(b"lost")
                raise ValueError("abort")
            with db.snapshot() as view:
                self.assertEqual(list(Heap(view, root).scan()), [(rid, b"\x00OVF1")])

    def test_overflow_snapshot_reopens_with_exact_binary_payload(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            data = bytes(range(256)) * 40
            with db.transaction() as tx:
                heap = Heap.create(tx)
                rid = heap.append(data)
                root = heap.root
            db.checkpoint()
            with db.snapshot() as view:
                self.assertEqual(list(Heap(view, root).scan()), [(rid, data)])

    def test_released_overflow_page_is_reallocated(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            with db.transaction() as tx:
                heap = Heap.create(tx)
                number = heap._reserve_chunk()
                heap._release_chunk(number)
                self.assertEqual(heap._reserve_chunk(), number)
                self.assertEqual(tx.page_count, 2)

    def test_inline_delete_reuses_space_and_keeps_other_rid(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            with db.transaction() as tx:
                heap = Heap.create(tx)
                a, b = heap.append(b"a" * 1900), heap.append(b"keep")
                heap.delete(a)
                c = heap.append(b"c" * 1900)
                self.assertEqual((a[0], c[0], heap.get(b)), (b[0], b[0], b"keep"))
                with self.assertRaises(KeyError):
                    heap.get(a)

    def test_old_snapshot_survives_overflow_delete_and_page_reuse(self):
        with TemporaryDirectory() as directory:
            db = Database(Path(directory, "db"))
            original, replacement = b"a" * 9000, b"b" * 9000
            with db.transaction() as tx:
                heap = Heap.create(tx)
                root, old_rid = heap.root, heap.append(original)
            with db.snapshot() as old:
                size = old.page_count
                with db.transaction() as tx:
                    heap = Heap(tx, root)
                    heap.delete(old_rid)
                    new_rid = heap.append(replacement)
                    self.assertEqual(tx.page_count, size)
                self.assertEqual(Heap(old, root).get(old_rid), original)
                with db.snapshot() as new:
                    self.assertEqual(list(Heap(new, root).scan()), [(new_rid, replacement)])
            db.checkpoint()
            with db.snapshot() as reopened:
                self.assertEqual(Heap(reopened, root).get(new_rid), replacement)

import os
import tempfile
import unittest
from unittest.mock import patch

from pydb_vm.io_layer.page import empty_page
from pydb_vm.io_layer.wal import COMMIT, IMAGE, decode_frame, frame, read_frame_at
from pydb_vm.io_layer.wal import committed_transactions
from pydb_vm.io_layer.wal import WalWriter, _pwrite_all


class FrameTests(unittest.TestCase):
    def test_page_and_commit_frames(self):
        for fields in ((IMAGE, 7, 3, bytes(4096)), (COMMIT, 7, 1, b"")):
            encoded = frame(*fields)
            self.assertEqual(decode_frame(encoded), fields)
            for index in (0, 4, len(encoded) - 1):
                broken = bytearray(encoded)
                broken[index] ^= 1
                with self.assertRaises(ValueError):
                    decode_frame(broken)
        with self.assertRaises(ValueError):
            frame(IMAGE, 1, 0, b"short")


class PositionalReadTests(unittest.TestCase):
    def test_complete_damaged_and_torn_frames(self):
        raw = frame(IMAGE, 3, 0, bytes(4096))
        with tempfile.TemporaryFile() as file:
            fd = file.fileno()
            os.pwrite(fd, raw, 0)
            self.assertEqual(read_frame_at(fd, 0), (decode_frame(raw), len(raw)))
            self.assertEqual(os.lseek(fd, 0, os.SEEK_CUR), 0)
            os.pwrite(fd, b"!", 20)
            with self.assertRaises(ValueError):
                read_frame_at(fd, 0)
            for size in (len(raw) - 1, 16, 15, 0):
                os.ftruncate(fd, size)
                self.assertIsNone(read_frame_at(fd, 0))


class TransactionTests(unittest.TestCase):
    def test_only_complete_groups_are_visible(self):
        first = frame(IMAGE, 1, 0, bytes(4096)) + frame(COMMIT, 2, 1)
        second = frame(IMAGE, 3, 2, bytes(4096))
        commit = frame(COMMIT, 4, 1)
        with tempfile.TemporaryFile() as file:
            fd = file.fileno()
            os.pwrite(fd, first + second + commit[:-1], 0)
            self.assertEqual(list(committed_transactions(fd)), [(2, 0, len(first))])
            os.pwrite(fd, commit, len(first + second))
            end = len(first + second + commit)
            self.assertEqual(list(committed_transactions(fd))[-1], (4, len(first), end))
            for bad_commit in (frame(COMMIT, 3, 1), frame(COMMIT, 4, 9)):
                os.pwrite(fd, bad_commit, len(first + second))
                with self.assertRaises(ValueError):
                    list(committed_transactions(fd))


class WalWriterTests(unittest.TestCase):
    def test_discards_uncommitted_suffix_before_reuse(self):
        committed = frame(COMMIT, 8, 0)
        with tempfile.TemporaryFile() as file:
            fd = file.fileno()
            _pwrite_all(fd, committed + frame(IMAGE, 9, 0, bytes(4096)), 0)
            writer = WalWriter(fd)
            self.assertEqual((writer.lsn, writer.end), (8, len(committed)))
            self.assertEqual(os.fstat(fd).st_size, len(committed))

    def test_retries_short_writes(self):
        write = os.pwrite
        with tempfile.TemporaryFile() as file:
            with patch("os.pwrite", side_effect=lambda fd, data, off: write(fd, data[:2], off)):
                self.assertEqual(_pwrite_all(file.fileno(), b"data", 2), 6)
            self.assertEqual(file.read(), b"\0\0data")

    def test_commit_syncs_and_stamps_copies(self):
        with tempfile.TemporaryFile() as file:
            fd = file.fileno()
            writer = WalWriter(fd)
            page = empty_page(3)
            with patch("os.fsync", wraps=os.fsync) as sync:
                self.assertEqual(writer.commit([(3, page), (3, page)]), 3)
                sync.assert_called_once_with(fd)
            (kind, lsn, number, image), offset = read_frame_at(fd, 0)
            self.assertEqual((kind, lsn, number), (IMAGE, 1, 3))
            self.assertEqual(int.from_bytes(image[4:12], "little"), 1)
            self.assertEqual(page[4:12], bytes(8))
            self.assertEqual(read_frame_at(fd, offset)[0][1], 2)
            with self.assertRaises(ValueError):
                writer.commit([(3, page), (4, page)])
            with self.assertRaises(RuntimeError):
                writer.commit([])
            self.assertEqual(WalWriter(fd).lsn, 3)

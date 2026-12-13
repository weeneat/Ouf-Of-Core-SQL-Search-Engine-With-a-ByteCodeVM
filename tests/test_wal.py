import os
import tempfile
import unittest

from pydb_vm.io_layer.wal import COMMIT, IMAGE, decode_frame, frame, read_frame_at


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

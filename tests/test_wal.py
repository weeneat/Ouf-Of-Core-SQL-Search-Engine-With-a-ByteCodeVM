import unittest

from pydb_vm.io_layer.wal import COMMIT, IMAGE, decode_frame, frame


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

import multiprocessing
import os
from pathlib import Path
import signal
import tempfile
import unittest
from unittest.mock import patch

from pydb_vm.io_layer import wal
from pydb_vm.io_layer.page import empty_page


def killed_commit(path, stage):
    with wal.open_wal(path) as writer:
        original = wal._pwrite_all

        def interrupt(fd, data, pos):
            if stage == "commit" and data.startswith(wal.COMMIT):
                os.pwrite(fd, data[:7], pos)
                os.kill(os.getpid(), signal.SIGKILL)
            end = original(fd, data, pos)
            if stage == "image" and data.startswith(wal.IMAGE):
                os.kill(os.getpid(), signal.SIGKILL)
            return end

        with patch.object(wal, "_pwrite_all", side_effect=interrupt):
            writer.commit([(1, empty_page(1)), (2, empty_page(2))])
        os.kill(os.getpid(), signal.SIGKILL)


class WalCrashTests(unittest.TestCase):
    def test_process_death_during_and_after_commit(self):
        for stage in ("image", "commit", "synced"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as directory:
                path = Path(directory, "wal")
                with wal.open_wal(path) as writer:
                    writer.commit([(0, empty_page(0))])
                child = multiprocessing.get_context("fork").Process(
                    target=killed_commit, args=(path, stage))
                child.start()
                child.join()
                self.assertEqual(child.exitcode, -signal.SIGKILL)
                with wal.open_wal(path) as writer, tempfile.TemporaryFile() as db:
                    self.assertEqual(wal.replay(writer.fd, db.fileno()), writer.lsn)
                    self.assertEqual(writer.lsn, 5 if stage == "synced" else 2)
                    self.assertEqual(os.fstat(db.fileno()).st_size,
                                     12288 if stage == "synced" else 4096)

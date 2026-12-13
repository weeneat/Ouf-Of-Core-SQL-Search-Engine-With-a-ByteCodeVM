import os
from pathlib import Path
import signal
import tempfile
import unittest
from unittest.mock import patch

from bench.wal_faults import killed_commit, run_killed
from pydb_vm.io_layer import wal
from pydb_vm.io_layer.page import empty_page


class WalCrashTests(unittest.TestCase):
    def test_process_death_during_and_after_commit(self):
        for stage in ("image", "commit", "synced"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as directory:
                path = Path(directory, "wal")
                with wal.open_wal(path) as writer:
                    writer.commit([(0, empty_page(0))])
                    pages = [(1, empty_page(1)), (2, empty_page(2))]
                    run_killed(killed_commit, writer, pages, stage)
                with wal.open_wal(path) as writer, tempfile.TemporaryFile() as db:
                    self.assertEqual(wal.replay(writer.fd, db.fileno()), writer.lsn)
                    self.assertEqual(writer.lsn, 5 if stage == "synced" else 2)
                    self.assertEqual(os.fstat(db.fileno()).st_size,
                                     12288 if stage == "synced" else 4096)


def killed_checkpoint(log, database, stage):
    with database.open("r+b") as db:
        target = "write_page" if stage == "partial database" else "replace"
        module = wal if target == "write_page" else os
        original = getattr(module, target)

        def interrupt(*args):
            original(*args)
            os.kill(os.getpid(), signal.SIGKILL)

        with patch.object(module, target, side_effect=interrupt):
            wal.checkpoint(log, db.fileno())


class CheckpointCrashTests(unittest.TestCase):
    def test_recovery_after_interrupted_checkpoint(self):
        for stage in ("partial database", "replaced WAL"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as directory:
                log, database = Path(directory, "wal"), Path(directory, "db")
                database.touch()
                with wal.open_wal(log) as writer:
                    writer.commit([(0, empty_page(0)), (1, empty_page(1))])
                run_killed(killed_checkpoint, log, database, stage)
                with database.open("r+b") as db:
                    self.assertEqual(wal.checkpoint(log, db.fileno()), 3)
                    for page_id in (0, 1):
                        expected = empty_page(page_id)
                        expected[4:12] = (page_id + 1).to_bytes(8, "little")
                        self.assertEqual(os.pread(db.fileno(), 4096, page_id * 4096), expected)


class VerificationTests(unittest.TestCase):
    def test_incorrect_recovered_bytes_fail_the_harness(self):
        from bench import wal_crash_check

        with tempfile.TemporaryDirectory() as folder:
            with patch.object(wal_crash_check, "read_record", return_value=b"wrong"):
                with self.assertRaisesRegex(RuntimeError, "missing page"):
                    wal_crash_check.check(folder, 1)

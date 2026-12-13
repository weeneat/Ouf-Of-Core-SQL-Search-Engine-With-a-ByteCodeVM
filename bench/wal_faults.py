"""Linux process-death injection for the WAL acceptance workload."""
import multiprocessing
import os
import signal
from unittest.mock import patch

from pydb_vm.io_layer import wal


def run_killed(target, *args):
    child = multiprocessing.get_context("fork").Process(target=target, args=args)
    child.start()
    child.join()
    if child.exitcode != -signal.SIGKILL:
        raise AssertionError(f"expected SIGKILL, got exit code {child.exitcode}")


def killed_commit(writer, pages, stage):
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
        writer.commit(pages)
    os.kill(os.getpid(), signal.SIGKILL)

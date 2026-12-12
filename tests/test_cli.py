from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


class CliTests(unittest.TestCase):
    def test_insert_then_scan_in_separate_processes(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "data"
            argv = [sys.executable, "-m", "pydb_vm"]
            rows = b"00ff0a\n\n" + b"ab" * 4076 + b"\n"
            subprocess.run([*argv, "insert", path], input=rows, check=True)
            actual = subprocess.check_output([*argv, "scan", path])
            self.assertEqual(actual, rows)
            failed = subprocess.run([*argv, "insert", path], input=b"zz\n", capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertIn(b"line 1: expected a hexadecimal record", failed.stderr)

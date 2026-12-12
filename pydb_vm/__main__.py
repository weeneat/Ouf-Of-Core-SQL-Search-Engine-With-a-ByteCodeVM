"""Insert or scan one hex-encoded record per line in a heap file."""
import argparse
import sys

from .io_layer.heap import append_record, scan_records
from .io_layer.pager import open_page_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("insert", "scan"))
    parser.add_argument("database")
    args = parser.parse_args()
    writing = args.operation == "insert"
    with open_page_file(args.database, writable=writing) as fd:
        if writing:
            for number, line in enumerate(sys.stdin.buffer, 1):
                try:
                    payload = bytes.fromhex(line.decode("ascii"))
                except ValueError:
                    parser.error(f"line {number}: expected a hexadecimal record")
                append_record(fd, payload)
        else:
            for payload in scan_records(fd):
                print(payload.hex())


if __name__ == "__main__":
    main()

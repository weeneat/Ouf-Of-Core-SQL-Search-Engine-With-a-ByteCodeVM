"""Execute SQL, checkpoint a database or access a separate raw heap."""
import argparse
import os
from pathlib import Path
import sys
import json

from .io_layer.heap import append_record, scan_records
from .io_layer.pager import open_page_file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("insert", "scan", "sql", "checkpoint"))
    parser.add_argument("database")
    parser.add_argument("statement", nargs="?", help="SQL or one statement per stdin line")
    args = parser.parse_args()
    if args.operation != "sql" and args.statement is not None:
        parser.error("only sql accepts a statement")
    if args.operation in ("sql", "checkpoint"):
        from .database import Database
        from .sql.engine import execute

        db = Database(args.database)
        try:
            if args.operation == "checkpoint":
                db.checkpoint()
                return
            statements = [args.statement] if args.statement is not None else sys.stdin
            for sql in statements:
                if sql.strip():
                    for row in execute(db, sql):
                        print(json.dumps(row, ensure_ascii=False))
        except (OSError, ValueError, RuntimeError) as error:
            parser.error(str(error))
        return
    writing = args.operation == "insert"
    with open_page_file(args.database, writable=writing) as fd:
        if writing:
            if Path(args.database + ".wal").exists() or any(os.pread(fd, 8, 4)):
                parser.error("raw inserts require a separate unstamped heap without a WAL")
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

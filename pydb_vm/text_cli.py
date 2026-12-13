"""Manage a text index by its metadata page ID."""
import argparse
import json
import sys

from .database import Database
from .index.ingest import ingest
from .index.text import TextIndex


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create")
    load = sub.add_parser("ingest", help="read JSON [document_id, text] lines from stdin")
    query = sub.add_parser("query")
    for cmd in (create, load, query):
        cmd.add_argument("database")
    for cmd in (load, query):
        cmd.add_argument("root", type=int)
    query.add_argument("query")
    query.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    db = Database(args.database)
    if args.command == "create":
        with db.transaction() as tx:
            root = TextIndex.create(tx).metadata
        print(root)
    elif args.command == "ingest":
        print(ingest(db, args.root, (json.loads(line) for line in sys.stdin)))
    else:
        with db.snapshot() as snapshot:
            print(json.dumps(TextIndex(snapshot, args.root).rank(args.query, args.limit)))


if __name__ == "__main__":
    main()

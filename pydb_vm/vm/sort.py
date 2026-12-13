"""Stable ORDER BY for flat SQL tuples, with a bounded merge fan-in."""
from contextlib import ExitStack
from heapq import merge
import json


def _write(path, rows):
    with path.open("w", encoding="utf-8") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False, allow_nan=False) + "\n")


def _read(stream):
    for line in stream:
        yield tuple(json.loads(line))


def _merge(paths, key, descending):
    with ExitStack() as stack:
        runs = [_read(stack.enter_context(path.open(encoding="utf-8"))) for path in paths]
        yield from merge(*runs, key=key, reverse=descending)

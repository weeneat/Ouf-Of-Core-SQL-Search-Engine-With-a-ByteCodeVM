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


FAN_IN = 8


def _passes(root, count, key, descending):
    """Compact each group into its first free slot, then stream the final merge."""
    while count > FAN_IN:
        for start in range(0, count, FAN_IN):
            stop = min(start + FAN_IN, count)
            paths = [root / str(i) for i in range(start, stop)]
            output = root / "merged"
            _write(output, _merge(paths, key, descending))
            for path in paths:
                path.unlink()
            output.rename(root / str(start // FAN_IN))
        count = (count + FAN_IN - 1) // FAN_IN
    yield from _merge([root / str(i) for i in range(count)], key, descending)

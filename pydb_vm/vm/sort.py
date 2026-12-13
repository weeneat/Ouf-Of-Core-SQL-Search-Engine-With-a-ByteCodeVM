"""Stable ORDER BY for flat SQL tuples, with a bounded merge fan-in."""
from contextlib import ExitStack, closing
from heapq import merge, nlargest, nsmallest
from itertools import islice
import json
from operator import itemgetter
from pathlib import Path
from sys import getsizeof, maxsize
from tempfile import TemporaryDirectory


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


RUN_BYTES = 4 << 20


def _external(rows, key, descending, directory):
    """Spill after about four MiB of Python row data, plus at most one row."""
    with ExitStack() as files:
        batch = []
        count = used = 0
        for row in rows:
            batch.append(row)
            used += getsizeof(row) + sum(map(getsizeof, row))
            if used >= RUN_BYTES:
                if count == 0:
                    root = Path(files.enter_context(TemporaryDirectory(dir=directory)))
                batch.sort(key=key, reverse=descending)
                _write(root / str(count), batch)
                count += 1
                batch.clear()
                used = 0
        batch.sort(key=key, reverse=descending)
        if not count:
            yield from batch
            return
        if batch:
            _write(root / str(count), batch)
            count += 1
            batch.clear()
        yield from _passes(root, count, key, descending)


def ordered(rows, column, descending, limit, *, directory=None):
    """Yield stable ORDER BY results, holding at most 16 winners for small limits."""
    key = itemgetter(column)
    if limit is not None:
        if limit < 0:
            raise ValueError("negative sort limit")
        if limit == 0:
            return
        if limit <= 16:
            select = nlargest if descending else nsmallest
            yield from select(limit, iter(rows), key=key)
            return
        if limit > maxsize:
            limit = None
    with closing(_external(rows, key, descending, directory)) as stream:
        yield from islice(stream, limit)

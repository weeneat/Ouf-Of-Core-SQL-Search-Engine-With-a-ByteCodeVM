"""Execute flat instructions over cursors, rows and scalar registers."""


import operator
from itertools import islice

from .sort import ordered

COMPARISONS = {"=": operator.eq, "!=": operator.ne, "<": operator.lt,
               "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def matches(row, column, op, value, high):
    if op == "between":
        return value <= row[column] <= high
    return COMPARISONS[op](row[column], value)


def filtered(rows, predicate):
    return (row for row in rows if matches(row, *predicate))


def scored(table, hits):
    for rid, score in hits:
        yield (*table.get(rid), score)


def joined(rows, left, table, right, filters, ranked=False, indexed=True):
    key, kind = table.columns[right]
    for row in rows:
        value = row[left]
        inner = table.range(key, value, value) if indexed and kind == "int" else table.scan()
        for _, other in inner:
            if other[right] == value and all(matches(other, *p) for p in filters):
                yield row[:-1] + other + row[-1:] if ranked else row + other


def run(program, tables, *, directory=None):
    registers = {}
    pc = 0
    while pc < len(program):
        op, *args = program[pc]
        pc += 1
        if op == "OPEN_CURSOR":
            dest, name = args
            registers[dest] = (row for _, row in tables[name].scan())
        elif op == "EVAL_PRED":
            cursor, *predicate = args
            registers[cursor] = filtered(registers[cursor], predicate)
        elif op == "LIMIT":
            cursor, count = args
            registers[cursor] = islice(registers[cursor], min(count, 2**63 - 1))
        elif op == "SEEK_GE":
            dest, name, column, low, high = args
            entries = tables[name].range(column, low, high)
            registers[dest] = (row for _, row in entries)
        elif op == "BM25_SCORE":
            dest, name, column, query, limit = args
            table = tables[name]
            hits = (table.scores(column, query) if limit is None
                    else table.rank(column, query, limit))
            registers[dest] = scored(table, hits)
        elif op in ("INDEX_JOIN", "NESTED_LOOP"):
            cursor, left, name, right, filters, ranked = args
            registers[cursor] = joined(registers[cursor], left, tables[name], right,
                                       filters, ranked, op == "INDEX_JOIN")
        elif op == "ORDER_BY":
            cursor, column, descending, limit = args
            registers[cursor] = ordered(registers[cursor], column, descending, limit,
                                        directory=directory)
        elif op == "SCAN_SCORE":
            from pydb_vm.index.scan import reference

            dest, name, column, query, limit = args
            table = tables[name]
            registers[dest] = scored(table, reference(table, column, query, limit))
        elif op == "NEXT":
            cursor, dest = args
            row = next(registers[cursor], None)
            if row is None:
                return
            registers[dest] = row
        elif op == "COLUMN":
            dest, source, column = args
            registers[dest] = registers[source][column]
        elif op == "YIELD_ROW":
            yield tuple(registers[i] for i in args)
        elif op == "JUMP":
            pc, = args
        else:
            raise ValueError(f"unknown opcode {op!r}")

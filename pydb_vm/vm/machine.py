"""Execute flat instructions over cursors, rows and scalar registers."""


import operator
from itertools import islice

COMPARISONS = {"=": operator.eq, "!=": operator.ne, "<": operator.lt,
               "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def matches(row, column, op, value, high):
    if op == "between":
        return value <= row[column] <= high
    return COMPARISONS[op](row[column], value)


def filtered(rows, predicate):
    return (row for row in rows if matches(row, *predicate))


def run(program, tables):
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

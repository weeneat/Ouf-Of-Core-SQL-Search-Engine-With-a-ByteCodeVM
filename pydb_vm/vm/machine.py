"""Execute flat instructions over cursors, rows and scalar registers."""


def run(program, tables):
    registers = {}
    pc = 0
    while pc < len(program):
        op, *args = program[pc]
        pc += 1
        if op == "OPEN_CURSOR":
            dest, name = args
            registers[dest] = (row for _, row in tables[name].scan())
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

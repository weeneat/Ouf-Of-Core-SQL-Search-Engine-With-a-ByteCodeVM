"""Run a single SQL statement. Consume or close SELECT iterators promptly."""
from pydb_vm.vm.machine import run
from .compiler import compile_select
from .parser import Create, Insert, parse
from .storage import Table


def execute(db, sql, *, indexes=True):
    query = parse(sql)
    if isinstance(query, (Create, Insert)):
        with db.transaction() as tx:
            if isinstance(query, Create):
                Table.create(tx, query.table, query.columns)
            else:
                Table.open(tx, query.table).insert(query.values)
        return
    with db.snapshot() as view:
        names = (query.table, query.join[0]) if query.join else (query.table,)
        tables = {name: Table.open(view, name) for name in names}
        code = compile_select(query, tables, indexes=indexes)
        if query.explain:
            for pc, instruction in enumerate(code):
                yield (pc, *instruction)
        else:
            yield from run(code, tables, directory=db.path.parent)

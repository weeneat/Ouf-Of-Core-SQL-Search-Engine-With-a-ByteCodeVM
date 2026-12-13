"""Bind SELECT expressions to typed positions in a cursor row."""


class Schema:
    def __init__(self, tables, left, right=None, match=False):
        if left == right:
            raise ValueError("self joins require aliases")
        self.columns = []
        for name in (left, right):
            if name is not None:
                self.columns.extend((name, key, kind) for key, kind in tables[name].columns)
        self.width = len(self.columns)
        if match:
            self.columns.append((None, "score", "float"))

    def resolve(self, name):
        if name == "score" and self.width < len(self.columns):
            return self.width
        indexes = [i for i, (table, key, _) in enumerate(self.columns)
                   if name == key or (table and name == f"{table}.{key}")]
        if len(indexes) != 1:
            raise ValueError(f"unknown or ambiguous column {name}")
        return indexes[0]

    def bind(self, predicate):
        i = self.resolve(predicate.column)
        kind = self.columns[i][2]
        for bound in (predicate.value, predicate.high):
            if bound is not None and isinstance(bound, str) != (kind == "text"):
                raise ValueError("predicate type mismatch")
        return i, predicate.op, predicate.value, predicate.high


def access(name, schema, predicates, indexes=True):
    """Choose an integer range, retaining all remaining filters for the VM."""
    if indexes:
        for i, (column, op, value, high) in enumerate(predicates):
            table, key, kind = schema.columns[column]
            if table != name or kind != "int" or not isinstance(value, int):
                continue
            bottom, top = -(1 << 63), (1 << 63) - 1
            bounds = {"=": (value, value), "<": (bottom, value - 1),
                      "<=": (bottom, value), ">": (value + 1, top),
                      ">=": (value, top), "between": (value, high)}
            if op in bounds and isinstance(bounds[op][1], int):
                return ("SEEK_GE", 0, name, key, *bounds[op]), predicates[:i] + predicates[i+1:]
    return ("OPEN_CURSOR", 0, name), predicates


def finish(program, schema, query, order):
    if order:
        program.append(("ORDER_BY", 0, *order, query.limit))
    elif query.limit is not None:
        program.append(("LIMIT", 0, query.limit))
    columns = (range(schema.width) if query.columns == ("*",)
               else [schema.resolve(key) for key in query.columns])
    loop = len(program)
    program.append(("NEXT", 0, 1))
    for dest, column in enumerate(columns, 2):
        program.append(("COLUMN", dest, 1, column))
    program.append(("YIELD_ROW", *range(2, 2 + len(columns))))
    program.append(("JUMP", loop))
    return program


def compile_select(query, tables, *, indexes=True):
    terms = [p for p in query.predicates if p.op == "match"]
    if len(terms) > 1:
        raise ValueError("unsupported cursor combination")
    schema = Schema(tables, query.table, query.join[0] if query.join else None, bool(terms))
    predicates = [schema.bind(p) for p in query.predicates if p.op != "match"]
    order = (schema.resolve(query.order[0]), query.order[1]) if query.order else None
    if terms:
        column, _, text, _ = schema.bind(terms[0])
        name, key, kind = schema.columns[column]
        if name != query.table or kind != "text":
            raise ValueError("MATCH requires a text column in the first table")
        default = (schema.width, True)
        order = order or default
        limit = query.limit if not predicates and not query.join and order == default else None
        if limit is not None:
            order = None
        if not indexes and limit is None:
            raise ValueError("forced text scans require a simple ranked LIMIT")
        op = "BM25_SCORE" if indexes else "SCAN_SCORE"
        source = (op, 0, name, key, text, limit)
        rest = predicates
    else:
        source, rest = access(query.table, schema, predicates, indexes)
    outer = len(tables[query.table].columns)
    program = [source, *(("EVAL_PRED", 0, *p) for p in rest if p[0] < outer)]
    if query.join:
        inner, a, b = query.join
        left, right = sorted((schema.resolve(a), schema.resolve(b)))
        if not left < outer <= right < schema.width:
            raise ValueError("JOIN must link the two tables")
        kind = schema.columns[right][2]
        if schema.columns[left][2] != kind:
            raise ValueError("join key types differ")
        filters = [(i - outer, *test) for i, *test in rest if outer <= i < schema.width]
        op = "INDEX_JOIN" if indexes and kind == "int" else "NESTED_LOOP"
        program.append((op, 0, left, inner, right - outer, filters, bool(terms)))
    program.extend(("EVAL_PRED", 0, *p) for p in rest if p[0] == schema.width)
    return finish(program, schema, query, order)

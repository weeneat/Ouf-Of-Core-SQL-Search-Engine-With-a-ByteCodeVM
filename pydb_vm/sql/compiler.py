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

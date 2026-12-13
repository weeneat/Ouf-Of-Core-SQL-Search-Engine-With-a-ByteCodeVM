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

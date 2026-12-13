"""Recursive descent over the supported SQL subset."""
import math
from dataclasses import dataclass

from .lexer import lex


_KEYWORDS = set("create table insert into values explain select from join on where and "
                "between match order by asc desc limit or not null as".split())


@dataclass(frozen=True)
class Create:
    table: str
    columns: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class Insert:
    table: str
    values: tuple[int | float | str, ...]


class _Parser:
    def __init__(self, sql):
        self.tokens = iter(lex(sql))
        self.word = next(self.tokens, None)

    def take(self):
        word = self.word
        if word is None:
            raise ValueError("unexpected end of statement")
        self.word = next(self.tokens, None)
        return word

    def accept(self, word):
        if self.word != word:
            return False
        self.take()
        return True

    def expect(self, word):
        if not self.accept(word):
            raise ValueError(f"expected {word!r}, got {self.word!r}")

    def name(self):
        word = self.take()
        if not word.isidentifier() or word in _KEYWORDS:
            raise ValueError(f"expected a name, got {word!r}")
        return word

    def listed(self, item):
        result = [item()]
        while self.accept(","):
            result.append(item())
        return tuple(result)

    def literal(self):
        word = self.take()
        if word.startswith("'"):
            return word[1:-1].replace("''", "'")
        if "." in word or "e" in word:
            value = float(word)
            if not math.isfinite(value):
                raise ValueError("non-finite SQL float")
            return value
        return int(word)

    def insert(self):
        self.expect("into")
        table = self.name()
        self.expect("values")
        self.expect("(")
        values = self.listed(self.literal)
        self.expect(")")
        return Insert(table, values)

    def definition(self):
        name = self.name()
        kind = self.take()
        kind = {"integer": "int", "real": "float"}.get(kind, kind)
        if kind not in ("int", "float", "text"):
            raise ValueError(f"unsupported column type {kind!r}")
        return name, kind

    def create(self):
        self.expect("table")
        table = self.name()
        self.expect("(")
        columns = self.listed(self.definition)
        self.expect(")")
        if len(dict(columns)) != len(columns):
            raise ValueError("duplicate column")
        return Create(table, columns)


def parse(sql: str):
    parser = _Parser(sql)
    if parser.accept("create"):
        statement = parser.create()
    else:
        parser.expect("insert")
        statement = parser.insert()
    parser.accept(";")
    if parser.word is not None:
        raise ValueError(f"unexpected SQL token {parser.word!r}")
    return statement

"""Recursive descent over the supported SQL subset."""
from dataclasses import dataclass

from .lexer import lex


_KEYWORDS = set("create table insert into values explain select from join on where and "
                "between match order by asc desc limit or not null as".split())


@dataclass(frozen=True)
class Create:
    table: str
    columns: tuple[tuple[str, str], ...]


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
    parser.expect("create")
    statement = parser.create()
    parser.accept(";")
    if parser.word is not None:
        raise ValueError(f"unexpected SQL token {parser.word!r}")
    return statement

"""Recursive descent over the supported SQL subset."""
from dataclasses import dataclass

from .lexer import lex


_KEYWORDS = set("create table insert into values explain select from join on where and "
                "between match order by asc desc limit or not null as".split())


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

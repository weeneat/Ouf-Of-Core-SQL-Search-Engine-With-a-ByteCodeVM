"""Tokenize one statement. Keep quoted text intact until literal conversion."""
import re


_TOKEN = re.compile(
    r"\s+|[A-Za-z_][A-Za-z_0-9]*|"
    r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?(?![A-Za-z_0-9])|"
    r"'[^']*(?:''[^']*)*'|<=|>=|<>|!=|[(),.*;=<>]"
)


def lex(sql: str) -> list[str]:
    words = []
    offset = 0
    while offset < len(sql):
        token = _TOKEN.match(sql, offset)
        if token is None:
            raise ValueError(f"invalid SQL token at offset {offset}")
        word = token.group()
        if not word.isspace():
            words.append(word if word.startswith("'") else word.lower())
        offset = token.end()
    return words

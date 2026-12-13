"""SQL row format. The catalog supplies column order and field types."""
import math
from struct import Struct

INTEGER = Struct("<q")
FLOAT = Struct("<d")
LENGTH = Struct("<I")


def encode(columns, values):
    if len(columns) != len(values):
        raise ValueError("wrong number of values")
    parts = []
    for (name, kind), value in zip(columns, values):
        if kind == "int" and type(value) is int and -(1 << 63) <= value < 1 << 63:
            parts.append(INTEGER.pack(value))
        elif kind == "float" and type(value) in (float, int):
            try:
                if math.isfinite(value):
                    parts.append(FLOAT.pack(value))
                    continue
            except OverflowError:
                pass
            raise ValueError(f"invalid float for {name}")
        elif kind == "text" and isinstance(value, str):
            raw = value.encode("utf-8")
            if len(raw) >= 1 << 32:
                raise ValueError("text field too large")
            parts.extend((LENGTH.pack(len(raw)), raw))
        else:
            raise ValueError(f"invalid {kind} for {name}")
    return b"".join(parts)


LAYOUT = {"int": INTEGER, "float": FLOAT, "text": LENGTH}


def decode(columns, raw):
    offset = 0
    values = []
    for _, kind in columns:
        layout = LAYOUT[kind]
        if len(raw) - offset < layout.size:
            raise ValueError("truncated SQL field")
        value, = layout.unpack_from(raw, offset)
        offset += layout.size
        if kind == "text":
            end = offset + value
            if end > len(raw):
                raise ValueError("truncated SQL text")
            value = raw[offset:end].decode("utf-8")
            offset = end
        if kind == "float" and not math.isfinite(value):
            raise ValueError("non-finite SQL field")
        values.append(value)
    if offset != len(raw):
        raise ValueError("unexpected trailing SQL data")
    return tuple(values)

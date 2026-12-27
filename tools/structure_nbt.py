"""Bedrock v1 little-endian NBT. The palette and block positions use Z-fastest order."""

from __future__ import annotations

from struct import pack

BYTE = 1
INT, STRING, LIST, COMPOUND = 3, 8, 9, 10


def string(value: str) -> bytes:
    data = value.encode("utf-8")
    return pack("<H", len(data)) + data


def tag(kind: int, name: str, data: bytes) -> bytes:
    return bytes([kind]) + string(name) + data


def compound(*fields: bytes) -> bytes:
    return b"".join(fields) + b"\x00"


def sequence(kind: int, entries: list[bytes]) -> bytes:
    return pack("<Bi", kind, len(entries)) + b"".join(entries)


def integers(values: list[int]) -> bytes:
    return pack(f"<Bi{len(values)}i", INT, len(values), *values)


def value(key: str, data: bool | str | int) -> bytes:
    if isinstance(data, bool):
        return tag(BYTE, key, bytes([int(data)]))
    if isinstance(data, int):
        return tag(INT, key, pack("<i", data))
    return tag(STRING, key, string(data))


def encode(size, cells, block_entities) -> bytes:
    """Missing positions leave existing blocks untouched. Explicit air clears interiors."""
    width, height, depth = size
    ids = {}
    indices = [-1] * (width * height * depth)
    positions = []
    for (x, y, z), (name, states) in sorted(cells.items()):
        if not (0 <= x < width and 0 <= y < height and 0 <= z < depth):
            raise ValueError(f"Block {name} at {(x, y, z)} outside {size}")
        index = (x * height + y) * depth + z
        indices[index] = ids.setdefault((name, states), len(ids))
        if (x, y, z) in block_entities:
            data = compound(
                value("x", x), value("y", y), value("z", z), value("isMovable", True),
                *block_entities[x, y, z],
            )
            positions.append(tag(COMPOUND, str(index), compound(tag(COMPOUND, "block_entity_data", data))))

    palette = [
        compound(
            value("name", name),
            tag(COMPOUND, "states", compound(*(value(k, v) for k, v in states))),
            value("version", 18168865),
        ) for name, states in ids
    ]
    default = compound(
        tag(LIST, "block_palette", sequence(COMPOUND, palette)),
        tag(COMPOUND, "block_position_data", compound(*positions)),
    )
    data = compound(
        tag(LIST, "block_indices", sequence(LIST, [integers(indices), integers([-1] * len(indices))])),
        tag(LIST, "entities", sequence(COMPOUND, [])),
        tag(COMPOUND, "palette", compound(tag(COMPOUND, "default", default))),
    )
    return tag(COMPOUND, "", compound(
        value("format_version", 1),
        tag(LIST, "size", integers(size)),
        tag(COMPOUND, "structure", data),
        tag(LIST, "structure_world_origin", integers([0, 0, 0])),
    ))

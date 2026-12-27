"""Two original pixel motifs for distinguishing the optional packs in Bedrock."""

from struct import pack
from zlib import compress, crc32

WORLD = (
    "................",
    "....g......g....",
    "...ggg....ggg...",
    "..ggggg..o.g....",
    "....g...oyo.....",
    ".......oyyyo....",
    "......oyyyyyo...",
    ".....oyyyyyyyo..",
    "....ooooooooooo.",
    ".....owwwwwwo...",
    ".gg..owbwwowo...",
    "gggg.owbwwowo...",
    "gggggoooooyooogg",
    "gggggggggyyygggg",
    "ggggggggyyyygggg",
    "................",
)
PATROL = (
    "................",
    ".......ww.......",
    "......wyww......",
    ".......oo.......",
    "...rrrryrrrrr...",
    "...rwwwywwwr....",
    "...rwwwywwwr....",
    "...rrwwywwrr....",
    "...rrrwywrrr....",
    "...rrrryrrrrr...",
    ".......oo.......",
    "....r..oo..r....",
    "...rrr.oo.rrr...",
    "..rr.rryyrr.rr..",
    ".......yy.......",
    "................",
)
COLORS = {".": "1e2c38", "r": "d55640", "w": "fff3cd", "y": "f4b852",
          "b": "5aa6bc", "g": "86af63", "o": "905534"}


def icon(rows):
    def chunk(kind, data):
        return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))

    assert len(rows) == 16 and all(len(row) == 16 for row in rows)
    pixels = b"".join((b"\0" + b"".join(bytes.fromhex(COLORS[c]) * 4 for c in row)) * 4 for row in rows)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", pack(">2I5B", 64, 64, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", compress(pixels)) + chunk(b"IEND", b""))

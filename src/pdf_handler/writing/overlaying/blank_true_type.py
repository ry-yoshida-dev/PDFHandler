from __future__ import annotations

import struct

UNITS_PER_EM = 1000
ASCENT = 880
DESCENT = -120
MAGIC_NUMBER = 0x5F0F3CF5
CHECKSUM_TARGET = 0xB1B0AFBA


def blank_true_type() -> bytes:
    """
    Make a TrueType font with a single glyph that covers no area.

    The glyph is a line there and back between opposite corners of the em square. Without that
    extent, PDFium takes vertical text for empty and skips it.

    PDF files should bring their fonts along, even for text that is never drawn.

    Returns
    -------
    bytes
        Content of the font file, with the tables PDF asks for.
    """
    head = struct.pack(
        ">IIIIHHqqhhhhHHhhh",
        *(0x00010000, 0x00010000, 0, MAGIC_NUMBER, 0, UNITS_PER_EM, 0, 0),
        *(0, DESCENT, UNITS_PER_EM, ASCENT, 0, 8, 2, 0, 0),
    )
    glyph = struct.pack(
        ">hhhhhHH2B4h",
        *(1, 0, DESCENT, UNITS_PER_EM, ASCENT),
        *(1, 0, 1, 1),
        *(0, UNITS_PER_EM, DESCENT, ASCENT - DESCENT),
    )
    metrics = (ASCENT, DESCENT, 0, UNITS_PER_EM, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1)
    tables = {
        b"glyf": glyph,
        b"head": head,
        b"hhea": struct.pack(">IhhhH11hH", 0x00010000, *metrics),
        b"hmtx": struct.pack(">Hh", UNITS_PER_EM, 0),
        b"loca": struct.pack(">HH", 0, len(glyph) // 2),
        b"maxp": struct.pack(">I14H", 0x00010000, 1, 2, 1, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0),
    }
    font = _joined(tables)
    adjustment = (CHECKSUM_TARGET - _checksum(font)) % 2**32
    tables[b"head"] = head[:8] + struct.pack(">I", adjustment) + head[12:]
    return _joined(tables, {b"head": _checksum(head)})


def _joined(tables: dict[bytes, bytes], checksums: dict[bytes, int] | None = None) -> bytes:
    count = len(tables)
    power = count.bit_length() - 1
    directory = struct.pack(
        ">IHHHH", 0x00010000, count, 16 * 2**power, power, 16 * (count - 2**power)
    )
    content = b""
    start = len(directory) + 16 * count
    for tag, table in sorted(tables.items()):
        checksum = (checksums or {}).get(tag, _checksum(table))
        directory += struct.pack(">4sIII", tag, checksum, start + len(content), len(table))
        content += _padded(table)
    return directory + content


def _padded(table: bytes) -> bytes:
    return table + bytes(-len(table) % 4)


def _checksum(table: bytes) -> int:
    padded = _padded(table)
    return sum(struct.unpack(f">{len(padded) // 4}I", padded)) % 2**32

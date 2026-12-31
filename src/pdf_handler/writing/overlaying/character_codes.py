from __future__ import annotations

import unicodedata

from .blank_true_type import UNITS_PER_EM

CODE_LIMIT = 2**16
# A section of a character map may hold this many entries.
SECTION_SIZE = 100
MAP_START = b"""/CIDInit /ProcSet findresource begin
12 dict begin
begincmap
/CIDSystemInfo << /Registry (Adobe) /Ordering (UCS) /Supplement 0 >> def
/CMapName /Adobe-Identity-UCS def
/CMapType 2 def
1 begincodespacerange
<0000> <FFFF>
endcodespacerange
"""
MAP_END = b"""endcmap
CMapName currentdict /CMap defineresource pop
end
end
"""


class CharacterCodes:
    """Two-byte codes given to the characters of a document as they come up."""

    def __init__(self) -> None:
        self._codes: dict[str, int] = {}

    def encode(self, text: str) -> bytes:
        """
        Write a text in codes.

        Parameters
        ----------
        text : str
            The text.

        Returns
        -------
        bytes
            Two bytes for each character.

        Raises
        ------
        ValueError
            If the document has more different characters than there are codes.
        """
        for character in text:
            code = self._codes.setdefault(character, len(self._codes) + 1)
            if code >= CODE_LIMIT:
                raise ValueError(f"a document may have at most {CODE_LIMIT - 1} characters")
        return b"".join(self._codes[character].to_bytes(2) for character in text)

    def widths(self) -> list[tuple[int, int]]:
        """
        Get the widths that are not full.

        Returns
        -------
        list[tuple[int, int]]
            Code and width of every narrow character.
        """
        return [
            (code, width)
            for character, code in self._codes.items()
            if (width := character_width(character)) != UNITS_PER_EM
        ]

    def unicode_map(self) -> bytes:
        """
        Describe what the codes mean, which is what makes the text searchable.

        Returns
        -------
        bytes
            Content of a ``ToUnicode`` character map.
        """
        entries = [
            f"<{code:04X}> <{character.encode('utf-16-be').hex().upper()}>\n"
            for character, code in self._codes.items()
        ]
        sections = [
            entries[start : start + SECTION_SIZE] for start in range(0, len(entries), SECTION_SIZE)
        ]
        body = "".join(
            f"{len(section)} beginbfchar\n{''.join(section)}endbfchar\n" for section in sections
        )
        return MAP_START + body.encode("ascii") + MAP_END


def character_width(character: str) -> int:
    """
    Get the width a character takes up in horizontal text.

    Parameters
    ----------
    character : str
        The character.

    Returns
    -------
    int
        A full em for East Asian characters, and half of it for others.
    """
    is_wide = unicodedata.east_asian_width(character) in ("W", "F", "A")
    return UNITS_PER_EM if is_wide else UNITS_PER_EM // 2

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from ...backends.pdfium import CharacterAccess, PdfiumTextPage
from ...geometry import PageFrame
from .character import TextCharacter

LINE_BREAKS = frozenset({0x0A, 0x0D})
# PDFium gives this code for a hyphen that splits a word at the end of a line.
SPLITTING_HYPHEN = 0x02
HIGH_SURROGATES = range(0xD800, 0xDC00)
LOW_SURROGATES = range(0xDC00, 0xE000)


@dataclass(frozen=True)
class CharacterReader:
    """
    Reads the characters of a page.

    Attributes
    ----------
    text_page : PdfiumTextPage
        The text of the page.
    frame : PageFrame
        Visible area and rotation of the page.
    """

    text_page: PdfiumTextPage
    frame: PageFrame

    def read(self) -> Iterator[TextCharacter | None]:
        """
        Go through the characters in the order PDFium gives them.

        Yields
        ------
        TextCharacter | None
            A character, or ``None`` at a line break. Codes that are no character are left out.
        """
        access = CharacterAccess(self.text_page)
        high = 0
        for index in range(self.text_page.count_chars()):
            code = access.code(index)
            if code in LINE_BREAKS:
                yield None
                continue
            if code in HIGH_SURROGATES:
                high = code
                continue
            if code in LOW_SURROGATES:
                # Two halves make one character outside the basic plane, such as a rare kanji.
                code = 0x10000 + ((high - 0xD800) << 10) + (code - 0xDC00) if high else 0
            high = 0
            if code == SPLITTING_HYPHEN:
                code = ord("-")
            if code < 0x20:
                continue
            yield TextCharacter(
                chr(code),
                self.frame.shown(*self.text_page.get_charbox(index, loose=True)),
                "" if access.is_generated(index) else access.font_name(index),
                access.font_size(index),
            )

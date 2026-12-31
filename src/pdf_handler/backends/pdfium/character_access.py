from __future__ import annotations

import ctypes
from dataclasses import dataclass, field

from .library import PDFIUM
from .text_page import PdfiumTextPage

FONT_NAME_CAPACITY = 256


@dataclass(frozen=True)
class CharacterAccess:
    """
    Properties of single characters that ``pypdfium2`` only offers through its C interface.

    Attributes
    ----------
    text_page : PdfiumTextPage
        The text of a page.
    """

    text_page: PdfiumTextPage
    _font_name: ctypes.Array[ctypes.c_char] = field(
        default_factory=lambda: ctypes.create_string_buffer(FONT_NAME_CAPACITY),
        init=False,
        repr=False,
        compare=False,
    )

    def code(self, index: int) -> int:
        """
        Get the Unicode code of a character.

        Parameters
        ----------
        index : int
            Position of the character.

        Returns
        -------
        int
            Its code, half of a surrogate pair at times.
        """
        return PDFIUM.raw.FPDFText_GetUnicode(self.text_page, index)

    def is_generated(self, index: int) -> bool:
        """
        Tell whether PDFium added a character, such as a line break, that is not in the file.

        Parameters
        ----------
        index : int
            Position of the character.

        Returns
        -------
        bool
            Whether it was added.
        """
        return PDFIUM.raw.FPDFText_IsGenerated(self.text_page, index) == 1

    def font_size(self, index: int) -> float:
        """
        Get the font size of a character.

        Parameters
        ----------
        index : int
            Position of the character.

        Returns
        -------
        float
            Its size, before the transformation of the text.
        """
        return PDFIUM.raw.FPDFText_GetFontSize(self.text_page, index)

    def font_name(self, index: int) -> str:
        """
        Get the name of the font of a character.

        Parameters
        ----------
        index : int
            Position of the character.

        Returns
        -------
        str
            Its name, empty when unknown.
        """
        length = PDFIUM.raw.FPDFText_GetFontInfo(
            self.text_page, index, self._font_name, FONT_NAME_CAPACITY, None
        )
        if not 0 < length <= FONT_NAME_CAPACITY:
            return ""
        return self._font_name.value.decode("utf-8", errors="replace")

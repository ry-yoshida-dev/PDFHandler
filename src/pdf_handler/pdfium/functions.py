from __future__ import annotations

import ctypes
from typing import Protocol

from .text_page import PdfiumTextPage


class PdfiumFunctions(Protocol):
    """The part of the C interface in ``pypdfium2.raw`` this package calls."""

    FPDF_ERR_PASSWORD: int
    FPDF_PAGEOBJ_IMAGE: int

    def FPDFText_GetUnicode(self, text_page: PdfiumTextPage, index: int) -> int:
        """Get the UTF-16 code of a character."""
        ...

    def FPDFText_IsGenerated(self, text_page: PdfiumTextPage, index: int) -> int:
        """Tell with 1 whether PDFium added a character that is not in the file."""
        ...

    def FPDFText_GetFontSize(self, text_page: PdfiumTextPage, index: int) -> float:
        """Get the font size of a character."""
        ...

    def FPDFText_GetFontInfo(
        self,
        text_page: PdfiumTextPage,
        index: int,
        buffer: ctypes.Array[ctypes.c_char],
        capacity: int,
        flags: None,
    ) -> int:
        """Write the font name of a character, and get its length with the closing zero."""
        ...

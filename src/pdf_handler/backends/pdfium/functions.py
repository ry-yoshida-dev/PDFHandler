from __future__ import annotations

import ctypes
from typing import NewType, Protocol

from .page_object import PdfiumPageObject
from .text_page import PdfiumTextPage

PdfiumSegment = NewType("PdfiumSegment", object)


class PdfiumFunctions(Protocol):
    """The part of the C interface in ``pypdfium2.raw`` this package calls."""

    FPDF_ERR_PASSWORD: int
    FPDF_PAGEOBJ_IMAGE: int
    FPDF_PAGEOBJ_PATH: int
    FPDF_FILLMODE_NONE: int
    FPDF_SEGMENT_LINETO: int
    FPDF_SEGMENT_MOVETO: int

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

    def FPDFPath_CountSegments(self, path: PdfiumPageObject) -> int:
        """Count the segments of a path."""
        ...

    def FPDFPath_GetPathSegment(self, path: PdfiumPageObject, index: int) -> PdfiumSegment:
        """Get a segment of a path."""
        ...

    def FPDFPath_GetDrawMode(
        self, path: PdfiumPageObject, fill: ctypes.c_int, stroke: ctypes.c_int
    ) -> int:
        """Write how a path is filled and whether its outline is drawn."""
        ...

    def FPDFPathSegment_GetPoint(
        self, segment: PdfiumSegment, x: ctypes.c_float, y: ctypes.c_float
    ) -> int:
        """Write where a segment ends."""
        ...

    def FPDFPathSegment_GetType(self, segment: PdfiumSegment) -> int:
        """Get whether a segment is a line, a curve or a jump."""
        ...

    def FPDFPathSegment_GetClose(self, segment: PdfiumSegment) -> int:
        """Tell whether a segment is followed by a line to the start."""
        ...

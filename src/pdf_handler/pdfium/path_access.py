from __future__ import annotations

import ctypes
from collections.abc import Iterator
from dataclasses import dataclass

from .library import PDFIUM
from .page_object import PdfiumPageObject


@dataclass(frozen=True)
class PathAccess:
    """
    Shape of a drawn path, which ``pypdfium2`` only offers through its C interface.

    Attributes
    ----------
    path : PdfiumPageObject
        The path.
    """

    path: PdfiumPageObject

    def draw_mode(self) -> tuple[bool, bool]:
        """
        Get how the path is drawn.

        Returns
        -------
        tuple[bool, bool]
            Whether it is filled, and whether its outline is drawn.
        """
        fill, stroke = ctypes.c_int(), ctypes.c_int()
        PDFIUM.raw.FPDFPath_GetDrawMode(self.path, fill, stroke)
        return fill.value != PDFIUM.raw.FPDF_FILLMODE_NONE, stroke.value != 0

    def outlines(self) -> Iterator[list[tuple[float, float]]]:
        """
        Go through the connected parts that are made of straight lines only.

        Yields
        ------
        list[tuple[float, float]]
            Corners of a part in the coordinates of the page before cropping and rotation. A
            closed part ends where it starts.
        """
        raw = PDFIUM.raw
        corners: list[tuple[float, float]] = []
        is_straight = True
        for index in range(raw.FPDFPath_CountSegments(self.path)):
            segment = raw.FPDFPath_GetPathSegment(self.path, index)
            kind = raw.FPDFPathSegment_GetType(segment)
            if kind == raw.FPDF_SEGMENT_MOVETO:
                if is_straight and len(corners) > 1:
                    yield corners
                corners, is_straight = [], True
            elif kind != raw.FPDF_SEGMENT_LINETO:
                is_straight = False
            x, y = ctypes.c_float(), ctypes.c_float()
            raw.FPDFPathSegment_GetPoint(segment, x, y)
            corners.append(self._on_page(x.value, y.value))
            if raw.FPDFPathSegment_GetClose(segment):
                corners.append(corners[0])
        if is_straight and len(corners) > 1:
            yield corners

    def _on_page(self, x: float, y: float) -> tuple[float, float]:
        item: PdfiumPageObject | None = self.path
        while item is not None:
            x, y = item.get_matrix().on_point(x, y)
            item = item.container
        return x, y

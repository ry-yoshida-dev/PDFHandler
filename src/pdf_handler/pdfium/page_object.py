from __future__ import annotations

from typing import Protocol

from .bitmap import PdfiumBitmap
from .matrix import PdfiumMatrix


class PdfiumPageObject(Protocol):
    """The part of ``pypdfium2.PdfImage`` and its containers this package calls."""

    @property
    def container(self) -> PdfiumPageObject | None:
        """The form object that holds this one."""
        ...

    def get_bounds(self) -> tuple[float, float, float, float]:
        """Left, bottom, right and top, in the coordinates of the container."""
        ...

    def get_matrix(self) -> PdfiumMatrix:
        """Get the transformation from this object to its container."""
        ...

    def get_bitmap(self, render: bool = False) -> PdfiumBitmap:
        """Pixels of an image object."""
        ...

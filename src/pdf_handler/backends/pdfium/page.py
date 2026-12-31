from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import Protocol

from .bitmap import PdfiumBitmap
from .page_object import PdfiumPageObject
from .text_page import PdfiumTextPage


class PdfiumPage(Protocol):
    """The part of ``pypdfium2.PdfPage`` this package calls."""

    @property
    def raw(self) -> object | None:
        """The page in the C interface, ``None`` once the document is closed."""
        ...

    def get_rotation(self) -> int:
        """Clockwise rotation in degrees."""
        ...

    def get_bbox(self) -> tuple[float, float, float, float]:
        """Left, bottom, right and top of the visible area, before rotation."""
        ...

    def get_textpage(self) -> PdfiumTextPage:
        """Load the text."""
        ...

    def get_objects(self, filter: Sequence[int] | None = None) -> Iterator[PdfiumPageObject]:
        """Go through the page objects of some types, nested ones included."""
        ...

    def render(
        self, *, scale: float, grayscale: bool, draw_annots: bool, rev_byteorder: bool
    ) -> PdfiumBitmap:
        """Draw the page."""
        ...

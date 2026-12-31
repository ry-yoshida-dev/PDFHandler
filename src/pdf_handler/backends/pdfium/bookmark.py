from __future__ import annotations

from typing import Protocol

from .destination import PdfiumDestination


class PdfiumBookmark(Protocol):
    """The part of ``pypdfium2.PdfBookmark`` this package calls."""

    @property
    def level(self) -> int:
        """Depth in the outline, from zero."""
        ...

    def get_title(self) -> str:
        """Text shown for the entry."""
        ...

    def get_dest(self) -> PdfiumDestination | None:
        """Where the entry leads."""
        ...

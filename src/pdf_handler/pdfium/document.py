from __future__ import annotations

from collections.abc import Iterator
from typing import Protocol

from .bookmark import PdfiumBookmark
from .page import PdfiumPage


class PdfiumDocument(Protocol):
    """The part of ``pypdfium2.PdfDocument`` this package calls."""

    def __len__(self) -> int:
        """Count the pages."""
        ...

    def __getitem__(self, index: int) -> PdfiumPage:
        """Load a page."""
        ...

    def init_forms(self) -> None:
        """Load form fields, so that they are drawn."""
        ...

    def get_metadata_dict(self) -> dict[str, str]:
        """Entries of the document information dictionary, empty where missing."""
        ...

    def get_toc(self) -> Iterator[PdfiumBookmark]:
        """Go through the outline in reading order."""
        ...

    def close(self) -> None:
        """Free the document and its pages."""
        ...

from __future__ import annotations

from pathlib import Path
from typing import Protocol, cast

# pypdfium2 ships no types; this is the only file that imports it.
import pypdfium2  # type: ignore[import-untyped]
import pypdfium2.raw  # type: ignore[import-untyped]

from .document import PdfiumDocument
from .functions import PdfiumFunctions


class PdfiumLibrary(Protocol):
    """The part of the module ``pypdfium2`` this package uses."""

    raw: PdfiumFunctions
    PdfiumError: type[RuntimeError]

    def PdfDocument(self, source: Path | bytes, password: str | None = None) -> PdfiumDocument:
        """Open a document."""
        ...


PDFIUM = cast(PdfiumLibrary, pypdfium2)

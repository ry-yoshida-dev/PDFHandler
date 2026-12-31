from __future__ import annotations

from typing import Protocol


class PdfiumDestination(Protocol):
    """The part of ``pypdfium2.PdfDest`` this package calls."""

    def get_index(self) -> int | None:
        """Page the destination is on."""
        ...

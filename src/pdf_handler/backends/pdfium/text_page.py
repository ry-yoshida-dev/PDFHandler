from __future__ import annotations

from typing import Protocol


class PdfiumTextPage(Protocol):
    """The part of ``pypdfium2.PdfTextPage`` this package calls."""

    def count_chars(self) -> int:
        """Count the characters, generated ones included."""
        ...

    def get_charbox(self, index: int, loose: bool = False) -> tuple[float, float, float, float]:
        """Left, bottom, right and top of a character."""
        ...

from __future__ import annotations

from typing import Protocol


class PdfiumMatrix(Protocol):
    """The part of ``pypdfium2.PdfMatrix`` this package calls."""

    def on_rect(
        self, left: float, bottom: float, right: float, top: float
    ) -> tuple[float, float, float, float]:
        """Transform a rectangle and get its bounds."""
        ...

    def on_point(self, x: float, y: float) -> tuple[float, float]:
        """Transform a point."""
        ...

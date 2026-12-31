from __future__ import annotations

from typing import Literal, Protocol

from reportlab.lib.utils import ImageReader


class DrawingCanvas(Protocol):
    """The part of ``reportlab.pdfgen.canvas.Canvas`` this package calls, with complete types."""

    def setPageSize(self, size: tuple[float, float]) -> None:
        """Set the size of the current page."""
        ...

    def setFont(self, psfontname: str, size: float) -> None:
        """Choose the font of the text that follows."""
        ...

    def drawCentredString(self, x: float, y: float, text: str) -> None:
        """Write a text around a place."""
        ...

    def drawImage(
        self,
        image: ImageReader,
        x: float,
        y: float,
        width: float,
        height: float,
        mask: Literal["auto"] | None = None,
    ) -> tuple[int, int]:
        """Draw an image, see-through where it is with ``auto``, and get its size in pixels."""
        ...

    def getPageNumber(self) -> int:
        """Get the number of the current page, from one."""
        ...

    def showPage(self) -> None:
        """Finish the current page."""
        ...

    def save(self) -> None:
        """Write the file."""
        ...

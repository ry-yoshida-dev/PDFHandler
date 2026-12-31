from __future__ import annotations

from typing import Protocol

from PIL import Image


class PdfiumBitmap(Protocol):
    """The part of ``pypdfium2.PdfBitmap`` this package calls."""

    def to_pil(self) -> Image.Image:
        """View the bitmap as an image that may share its memory."""
        ...

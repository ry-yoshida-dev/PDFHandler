from __future__ import annotations

import math
from dataclasses import dataclass

from .recognized_line import RecognizedLine


@dataclass(frozen=True)
class RecognizedPage:
    """
    Text found in the image of a page, as drawn by ``PDFPage.render``.

    Attributes
    ----------
    page_index : int
        Position of the page in the document, from zero.
    lines : tuple[RecognizedLine, ...]
        Lines in reading order.
    dots_per_inch : float
        Resolution the page was drawn in, positive.
    """

    page_index: int
    lines: tuple[RecognizedLine, ...]
    dots_per_inch: float

    def __post_init__(self) -> None:
        if self.page_index < 0:
            raise ValueError(f"page_index must not be negative, got {self.page_index}")
        if not (self.dots_per_inch > 0.0 and math.isfinite(self.dots_per_inch)):
            raise ValueError(f"dots_per_inch must be positive and finite, got {self.dots_per_inch}")

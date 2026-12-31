from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Typography:
    """
    Sizes of the text in a new document.

    Attributes
    ----------
    font_size : float
        Size of paragraphs and tables in points, positive.
    line_spacing : float
        Distance between lines as a multiple of the font size, at least 1.
    heading_growth : float
        How much larger the headings of each level are than those below it, at least 1. Level 3
        and deeper have the size of paragraphs.
    """

    font_size: float = 10.5
    line_spacing: float = 1.6
    heading_growth: float = 1.3

    def __post_init__(self) -> None:
        if not (self.font_size > 0.0 and math.isfinite(self.font_size)):
            raise ValueError(f"font_size must be positive and finite, got {self.font_size}")
        for name, value in (
            ("line_spacing", self.line_spacing),
            ("heading_growth", self.heading_growth),
        ):
            if not (value >= 1.0 and math.isfinite(value)):
                raise ValueError(f"{name} must be finite and at least 1, got {value}")

    def heading_size(self, level: int) -> float:
        """
        Get the font size of a heading.

        Parameters
        ----------
        level : int
            Level from 1, the highest.

        Returns
        -------
        float
            Size in points.
        """
        return self.font_size * self.heading_growth ** max(3 - level, 0)

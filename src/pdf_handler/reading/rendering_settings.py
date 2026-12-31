from __future__ import annotations

import math
from dataclasses import dataclass

from ..geometry import POINTS_PER_INCH


@dataclass(frozen=True)
class RenderingSettings:
    """
    How a page is drawn as an image.

    Attributes
    ----------
    dots_per_inch : float
        Resolution, positive. 72 gives one pixel for each point.
    is_grayscale : bool
        Whether the image is gray instead of in color.
    is_annotated : bool
        Whether annotations, such as comments and highlights, are drawn.
    """

    dots_per_inch: float = 150.0
    is_grayscale: bool = False
    is_annotated: bool = True

    def __post_init__(self) -> None:
        if not (self.dots_per_inch > 0.0 and math.isfinite(self.dots_per_inch)):
            raise ValueError(f"dots_per_inch must be positive and finite, got {self.dots_per_inch}")

    @property
    def scale(self) -> float:
        """
        Pixels for each point of the page.

        Returns
        -------
        float
            The scale.
        """
        return self.dots_per_inch / POINTS_PER_INCH

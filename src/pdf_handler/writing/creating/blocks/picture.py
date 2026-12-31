from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

from PIL import Image


@dataclass(frozen=True)
class Picture:
    """
    An image in its own row.

    Attributes
    ----------
    image : Path | Image.Image
        File, or the image itself. JPEG files are taken over without loss, and
        of a file with several images the first is shown.
    width_share : float
        Width as a part of the space between the margins, in ``(0, 1]``. An image that would be
        higher than the page is made smaller.
    """

    image: Path | Image.Image
    width_share: float = 1.0

    def __post_init__(self) -> None:
        if not (0.0 < self.width_share <= 1.0) or math.isnan(self.width_share):
            raise ValueError(f"width_share must lie in (0, 1], got {self.width_share}")

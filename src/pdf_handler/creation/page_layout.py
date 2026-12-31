from __future__ import annotations

from dataclasses import dataclass

from ..geometry import PageSize
from ..rendering import POINTS_PER_INCH
from .paper_size import PaperSize

MILLIMETERS_PER_INCH = 25.4


@dataclass(frozen=True)
class PageLayout:
    """
    Paper and margins of a new document.

    Attributes
    ----------
    paper : PaperSize
        Format of the paper.
    is_landscape : bool
        Whether the long side lies at the bottom.
    margin : float
        Blank border on all sides, in millimeters, not negative.
    is_numbered : bool
        Whether the page number stands in the lower margin.
    """

    paper: PaperSize = PaperSize.A4
    is_landscape: bool = False
    margin: float = 20.0
    is_numbered: bool = False

    def __post_init__(self) -> None:
        if not 0.0 <= self.margin < self.paper.width / 2.0:
            raise ValueError(
                f"margin must lie in [0, {self.paper.width / 2.0}) millimeters, got {self.margin}"
            )

    @property
    def size(self) -> PageSize:
        """
        Size of the pages.

        Returns
        -------
        PageSize
            Width and height in points.
        """
        width, height = _points(self.paper.width), _points(self.paper.height)
        return PageSize(height, width) if self.is_landscape else PageSize(width, height)

    @property
    def margin_points(self) -> float:
        """
        Blank border on all sides.

        Returns
        -------
        float
            Width in points.
        """
        return _points(self.margin)


def _points(millimeters: float) -> float:
    return millimeters / MILLIMETERS_PER_INCH * POINTS_PER_INCH

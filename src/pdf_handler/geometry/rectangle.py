from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Rectangle:
    """
    Area on a page as it is shown, in points from its upper left corner.

    Attributes
    ----------
    left : float
        Distance of the left side from the left of the page.
    top : float
        Distance of the upper side from the top of the page.
    right : float
        Distance of the right side from the left of the page.
    bottom : float
        Distance of the lower side from the top of the page.
    """

    left: float
    top: float
    right: float
    bottom: float

    @classmethod
    def enclosing(cls, rectangles: Sequence[Rectangle]) -> Rectangle:
        """
        Get the smallest rectangle around others.

        Parameters
        ----------
        rectangles : Sequence[Rectangle]
            At least one rectangle.

        Returns
        -------
        Rectangle
            The rectangle around them.

        Raises
        ------
        ValueError
            If there is no rectangle.
        """
        if not rectangles:
            raise ValueError("at least one rectangle is needed")
        return cls(
            min(rectangle.left for rectangle in rectangles),
            min(rectangle.top for rectangle in rectangles),
            max(rectangle.right for rectangle in rectangles),
            max(rectangle.bottom for rectangle in rectangles),
        )

    @property
    def width(self) -> float:
        """
        Horizontal extent.

        Returns
        -------
        float
            Distance between the left and the right side.
        """
        return self.right - self.left

    @property
    def height(self) -> float:
        """
        Vertical extent.

        Returns
        -------
        float
            Distance between the upper and the lower side.
        """
        return self.bottom - self.top

    @property
    def center(self) -> tuple[float, float]:
        """
        Middle of the area.

        Returns
        -------
        tuple[float, float]
            Distance from the left and from the top of the page.
        """
        return (self.left + self.right) / 2.0, (self.top + self.bottom) / 2.0

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from .point import Point


@dataclass(frozen=True)
class Quadrilateral:
    """
    Area with four corners, named as seen by someone reading the text in it.

    Attributes
    ----------
    top_left : Point
        Upper left corner.
    top_right : Point
        Upper right corner.
    bottom_right : Point
        Lower right corner.
    bottom_left : Point
        Lower left corner.
    """

    top_left: Point
    top_right: Point
    bottom_right: Point
    bottom_left: Point

    @classmethod
    def from_coordinates(cls, corners: Sequence[Sequence[float]]) -> Quadrilateral:
        """
        Build the area from plain numbers, as text recognition gives them.

        Parameters
        ----------
        corners : Sequence[Sequence[float]]
            Four pairs of x and y, clockwise from the upper left corner.

        Returns
        -------
        Quadrilateral
            The area.

        Raises
        ------
        ValueError
            If there are not four pairs.
        """
        if len(corners) != 4 or any(len(corner) != 2 for corner in corners):
            raise ValueError(f"four pairs of x and y are needed, got {corners}")
        return cls(*(Point(float(x), float(y)) for x, y in corners))

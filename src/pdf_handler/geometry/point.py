from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Point:
    """
    A place in two dimensions.

    Attributes
    ----------
    x : float
        Horizontal position.
    y : float
        Vertical position.
    """

    x: float
    y: float

    def distance(self, other: Point) -> float:
        """
        Measure the way to another point.

        Parameters
        ----------
        other : Point
            The other point.

        Returns
        -------
        float
            Length of the straight line between them.
        """
        return math.hypot(other.x - self.x, other.y - self.y)

    def toward(self, other: Point, share: float) -> Point:
        """
        Go part of the way to another point.

        Parameters
        ----------
        other : Point
            The other point.
        share : float
            Part of the way, where 0 stays here and 1 arrives.

        Returns
        -------
        Point
            The place reached.
        """
        return Point(self.x + share * (other.x - self.x), self.y + share * (other.y - self.y))

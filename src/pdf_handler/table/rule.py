from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    """
    A straight horizontal or vertical line on a page as it is shown.

    Attributes
    ----------
    is_horizontal : bool
        Whether it runs from left to right instead of from top to bottom.
    position : float
        Distance from the top of the page, or from its left if the line is vertical.
    start : float
        Where the line starts, along its direction.
    end : float
        Where the line ends.
    """

    is_horizontal: bool
    position: float
    start: float
    end: float

    def crosses(self, other: Rule, tolerance: float) -> bool:
        """
        Tell whether a line of the other direction meets this one.

        Parameters
        ----------
        other : Rule
            The other line.
        tolerance : float
            How far they may miss each other.

        Returns
        -------
        bool
            Whether they meet. ``False`` for lines of the same direction.
        """
        return (
            self.is_horizontal != other.is_horizontal
            and self.start - tolerance <= other.position <= self.end + tolerance
            and other.start - tolerance <= self.position <= other.end + tolerance
        )

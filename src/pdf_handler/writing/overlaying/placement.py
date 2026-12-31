from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Point, Quadrilateral
from .blank_true_type import DESCENT, UNITS_PER_EM
from .character_codes import character_width


@dataclass(frozen=True)
class TextPlacement:
    """
    How text is stretched and turned to fill an area.

    Attributes
    ----------
    origin : Point
        Where the first character starts.
    right : Point
        Where a step of one em to the right of the text leads, relative to the origin.
    up : Point
        Where a step of one em to the top of the text leads, relative to the origin.
    """

    origin: Point
    right: Point
    up: Point

    @classmethod
    def horizontal(cls, text: str, corners: Quadrilateral) -> TextPlacement:
        """
        Fill an area with characters beside each other.

        Parameters
        ----------
        text : str
            At least one character.
        corners : Quadrilateral
            The area, in the coordinates of the file.

        Returns
        -------
        TextPlacement
            The placement.
        """
        ems = sum(character_width(character) for character in text) / UNITS_PER_EM
        return cls(
            corners.bottom_left.toward(corners.top_left, -DESCENT / UNITS_PER_EM),
            _step(corners.bottom_left, corners.bottom_right, ems),
            _step(corners.bottom_left, corners.top_left, 1.0),
        )

    @classmethod
    def vertical(cls, text: str, corners: Quadrilateral) -> TextPlacement:
        """
        Fill an area with characters below each other.

        Parameters
        ----------
        text : str
            At least one character.
        corners : Quadrilateral
            The area, in the coordinates of the file.

        Returns
        -------
        TextPlacement
            The placement.
        """
        return cls(
            corners.top_left.toward(corners.top_right, 0.5),
            _step(corners.top_left, corners.top_right, 1.0),
            _step(corners.bottom_left, corners.top_left, len(text)),
        )

    def operands(self) -> str:
        """
        Write the placement as the text matrix of a PDF file.

        Returns
        -------
        str
            Six numbers, for a font size of one point.
        """
        values = (self.right, self.up, self.origin)
        return " ".join(f"{value.x:.5f} {value.y:.5f}" for value in values)


def _step(start: Point, end: Point, count: float) -> Point:
    return Point((end.x - start.x) / count, (end.y - start.y) / count)

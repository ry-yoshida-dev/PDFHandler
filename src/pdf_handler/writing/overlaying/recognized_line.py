from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Quadrilateral


@dataclass(frozen=True)
class RecognizedLine:
    """
    A line of text found in the image of a page.

    Attributes
    ----------
    text : str
        What the line says.
    corners : Quadrilateral
        Its area in pixels of the image, from the upper left corner.
    is_vertical : bool
        Whether its characters stand below each other.
    """

    text: str
    corners: Quadrilateral
    is_vertical: bool = False

from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Rectangle


@dataclass(frozen=True)
class TextCharacter:
    """
    A character on a page.

    Attributes
    ----------
    text : str
        The character.
    rectangle : Rectangle
        Area it takes up in its line, blank margins included.
    font_name : str
        Name of its font, empty when unknown.
    font_size : float
        Size of its font in points, before any scaling of the text.
    """

    text: str
    rectangle: Rectangle
    font_name: str
    font_size: float

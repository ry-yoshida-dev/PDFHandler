from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Rectangle
from .character import TextCharacter


@dataclass(frozen=True)
class TextLine:
    """
    Consecutive characters on one line, horizontal or vertical.

    Attributes
    ----------
    characters : tuple[TextCharacter, ...]
        At least one character, in reading order.
    """

    characters: tuple[TextCharacter, ...]

    def __post_init__(self) -> None:
        if not self.characters:
            raise ValueError("a line needs at least one character")

    @property
    def text(self) -> str:
        """
        Text of the line.

        Returns
        -------
        str
            Its characters joined.
        """
        return "".join(character.text for character in self.characters)

    @property
    def rectangle(self) -> Rectangle:
        """
        Area of the line.

        Returns
        -------
        Rectangle
            The smallest rectangle around its characters.
        """
        return Rectangle.enclosing([character.rectangle for character in self.characters])

    @property
    def is_vertical(self) -> bool:
        """
        Whether the line runs down or up the page.

        Returns
        -------
        bool
            ``False`` for a single character.
        """
        first_x, first_y = self.characters[0].rectangle.center
        last_x, last_y = self.characters[-1].rectangle.center
        return abs(last_y - first_y) > abs(last_x - first_x)

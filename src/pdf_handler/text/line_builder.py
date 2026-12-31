from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass

from .character import TextCharacter
from .line import TextLine


@dataclass(frozen=True)
class TextLineBuilder:
    """
    Groups the characters of a page into lines.

    PDFium marks where lines break, but takes neighboring columns or table cells for one line,
    so lines are also split at wide gaps.

    Attributes
    ----------
    maximum_gap : float
        Widest gap within a line, as a multiple of the font size, positive. ``inf`` never splits
        a line.
    """

    maximum_gap: float = 1.5

    def __post_init__(self) -> None:
        if not self.maximum_gap > 0.0:
            raise ValueError(f"maximum_gap must be positive, got {self.maximum_gap}")

    def build(self, characters: Iterable[TextCharacter | None]) -> tuple[TextLine, ...]:
        """
        Group characters.

        Parameters
        ----------
        characters : Iterable[TextCharacter | None]
            Characters in the order of the page, with ``None`` at every line break.

        Returns
        -------
        tuple[TextLine, ...]
            Lines with visible text, without blanks at their ends.
        """
        lines: list[TextLine] = []
        current: list[TextCharacter] = []
        for character in characters:
            is_break = character is None or (
                bool(current)
                and not character.text.isspace()
                and self._is_apart(current, character)
            )
            if is_break:
                lines += _trimmed(current)
                current = []
            if character is not None:
                current.append(character)
        return (*lines, *_trimmed(current))

    def _is_apart(self, line: list[TextCharacter], character: TextCharacter) -> bool:
        if character.text.isspace():
            return False
        before = next((other for other in reversed(line) if not other.text.isspace()), None)
        if before is None:
            return False
        first, second = before.rectangle, character.rectangle
        across = max(second.left - first.right, first.left - second.right, 0.0)
        along = max(second.top - first.bottom, first.top - second.bottom, 0.0)
        # The font size does not include scaling, unlike the height of the characters.
        size = max(min(first.width, first.height), min(second.width, second.height))
        size = max(size, min(before.font_size, max(first.width, first.height)))
        return math.hypot(across, along) > self.maximum_gap * size


def _trimmed(characters: list[TextCharacter]) -> list[TextLine]:
    visible = [place for place, character in enumerate(characters) if not character.text.isspace()]
    if not visible:
        return []
    return [TextLine(tuple(characters[visible[0] : visible[-1] + 1]))]

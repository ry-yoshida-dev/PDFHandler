from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Heading:
    """
    A heading, which also becomes an entry of the outline.

    Attributes
    ----------
    text : str
        What it says, not blank.
    level : int
        Depth from 1, the highest.
    """

    text: str
    level: int = 1

    def __post_init__(self) -> None:
        if not self.text.strip():
            raise ValueError("a heading must not be blank")
        if self.level < 1:
            raise ValueError(f"level must be at least 1, got {self.level}")

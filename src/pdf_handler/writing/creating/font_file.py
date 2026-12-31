from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FontFile:
    """
    A TrueType font on disk, whose used characters are embedded in the new file.

    Attributes
    ----------
    path : Path
        File ending in ``.ttf`` or ``.ttc``. Fonts with PostScript outlines, which most ``.otf``
        files have, are not supported.
    index : int
        Which font of a collection to take, from zero.
    """

    path: Path
    index: int = 0

    def __post_init__(self) -> None:
        if self.index < 0:
            raise ValueError(f"index must not be negative, got {self.index}")

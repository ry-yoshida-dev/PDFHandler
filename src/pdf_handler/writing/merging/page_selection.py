from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ...geometry import PageRotation


@dataclass(frozen=True)
class PageSelection:
    """
    Pages taken from a PDF file.

    Attributes
    ----------
    source : Path | bytes
        File, or its content.
    page_indices : tuple[int, ...] | None
        Pages from zero, in the order wanted, where a page may come more than once. ``None``
        takes all pages.
    rotation : PageRotation
        Rotation added to the one the pages already have.
    password : str | None
        Password of an encrypted file.
    """

    source: Path | bytes = field(repr=False)
    page_indices: tuple[int, ...] | None = None
    rotation: PageRotation = PageRotation.NONE
    password: str | None = field(default=None, repr=False)

    def __post_init__(self) -> None:
        if self.page_indices is not None and not self.page_indices:
            raise ValueError("page_indices must not be empty; None takes all pages")
        if self.page_indices is not None and min(self.page_indices) < 0:
            raise ValueError(f"page_indices must not be negative, got {self.page_indices}")

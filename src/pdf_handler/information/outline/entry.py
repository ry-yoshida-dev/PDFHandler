from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class OutlineEntry:
    """
    An entry of the outline shown beside the pages.

    Attributes
    ----------
    title : str
        Text shown for it.
    page_index : int | None
        Page it leads to, from zero. ``None`` leads nowhere.
    children : tuple[OutlineEntry, ...]
        Entries below it.
    """

    title: str
    page_index: int | None
    children: tuple[OutlineEntry, ...] = ()

    def __post_init__(self) -> None:
        if self.page_index is not None and self.page_index < 0:
            raise ValueError(f"page_index must not be negative, got {self.page_index}")

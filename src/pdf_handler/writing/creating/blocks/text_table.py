from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TextTable:
    """
    A table of texts with lines between its cells.

    Attributes
    ----------
    rows : tuple[tuple[str, ...], ...]
        Texts by row and column, with at least one row and rows of equal length.
    column_shares : tuple[float, ...] | None
        Widths of the columns in relation to each other, positive. ``None`` makes them equal.
    is_header_first : bool
        Whether the first row is a header, which is shaded and repeated on every page.
    """

    rows: tuple[tuple[str, ...], ...]
    column_shares: tuple[float, ...] | None = None
    is_header_first: bool = True

    def __post_init__(self) -> None:
        if not self.rows or not self.rows[0]:
            raise ValueError("a table needs at least one row and one column")
        if any(len(row) != len(self.rows[0]) for row in self.rows):
            raise ValueError("the rows of a table must have the same length")
        if self.column_shares is not None and (
            len(self.column_shares) != len(self.rows[0])
            or not all(share > 0.0 for share in self.column_shares)
        ):
            raise ValueError(
                f"column_shares needs a positive number for each column, got {self.column_shares}"
            )

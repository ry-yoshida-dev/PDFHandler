from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Rectangle


@dataclass(frozen=True)
class CellArea:
    """
    Place of a cell in its grid and on the page.

    Attributes
    ----------
    rows : range
        Rows it covers.
    columns : range
        Columns it covers.
    rectangle : Rectangle
        Area on the page.
    """

    rows: range
    columns: range
    rectangle: Rectangle

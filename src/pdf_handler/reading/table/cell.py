from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Rectangle
from ..text import TextLine


@dataclass(frozen=True)
class TableCell:
    """
    A cell of a table, which may cover several rows and columns.

    Attributes
    ----------
    rows : range
        Rows it covers, from zero.
    columns : range
        Columns it covers, from zero.
    rectangle : Rectangle
        Its area on the page.
    lines : tuple[TextLine, ...]
        Lines of text in it.
    """

    rows: range
    columns: range
    rectangle: Rectangle
    lines: tuple[TextLine, ...]

    @property
    def text(self) -> str:
        """
        Text of the cell.

        Returns
        -------
        str
            Its lines, separated by line breaks. Empty for an empty cell.
        """
        return "\n".join(line.text for line in self.lines)

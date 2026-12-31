from __future__ import annotations

from dataclasses import dataclass

from ...geometry import Rectangle
from .cell import TableCell


@dataclass(frozen=True)
class Table:
    """
    A table on a page.

    Attributes
    ----------
    row_count : int
        Number of rows.
    column_count : int
        Number of columns.
    cells : tuple[TableCell, ...]
        Cells by row and column, which cover the table without overlap.
    """

    row_count: int
    column_count: int
    cells: tuple[TableCell, ...]

    @property
    def rectangle(self) -> Rectangle:
        """
        Area of the table.

        Returns
        -------
        Rectangle
            The smallest rectangle around its cells.
        """
        return Rectangle.enclosing([cell.rectangle for cell in self.cells])

    def texts(self) -> list[list[str]]:
        """
        Get the texts as rows of equal length, ready for a data frame or a CSV file.

        Returns
        -------
        list[list[str]]
            Text by row and column. A cell that covers several fields repeats its text in each.
        """
        rows = [[""] * self.column_count for _ in range(self.row_count)]
        for cell in self.cells:
            for row in cell.rows:
                for column in cell.columns:
                    rows[row][column] = cell.text
        return rows

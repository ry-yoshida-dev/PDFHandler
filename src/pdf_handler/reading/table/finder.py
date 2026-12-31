from __future__ import annotations

import math
from bisect import bisect_right
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, field

from ...backends.pdfium import PdfiumPageObject
from ...geometry import PageFrame
from ..text import TextCharacter, TextLineBuilder, with_columns_from_right
from .cell import TableCell
from .grid import Grid, connected_grids
from .rule_reader import read_rules
from .table import Table


@dataclass(frozen=True)
class TableFinder:
    """
    Finds tables by the lines drawn between their cells.

    Tables whose columns are only set apart by blank space are not found.

    Attributes
    ----------
    tolerance : float
        How far lines may miss each other and still meet, in points, not negative.
    maximum_thickness : float
        Thickest filled rectangle, in points, that is taken for a line, not negative.
    line_builder : TextLineBuilder
        How characters in a cell are grouped into lines.
    """

    tolerance: float = 2.0
    maximum_thickness: float = 3.0
    line_builder: TextLineBuilder = field(default_factory=lambda: TextLineBuilder(math.inf))

    def __post_init__(self) -> None:
        for name, value in (
            ("tolerance", self.tolerance),
            ("maximum_thickness", self.maximum_thickness),
        ):
            if not (value >= 0.0 and math.isfinite(value)):
                raise ValueError(f"{name} must be finite and not negative, got {value}")

    def find(
        self,
        paths: Iterable[PdfiumPageObject],
        frame: PageFrame,
        characters: Sequence[TextCharacter | None],
    ) -> tuple[Table, ...]:
        """
        Find the tables of a page.

        Parameters
        ----------
        paths : Iterable[PdfiumPageObject]
            Paths drawn on the page.
        frame : PageFrame
            Visible area and rotation of the page.
        characters : Sequence[TextCharacter | None]
            Characters of the page, with ``None`` at every line break.

        Returns
        -------
        tuple[Table, ...]
            Tables with text, from top to bottom.
        """
        rules = list(read_rules(paths, frame, self.maximum_thickness))
        tables = (self._table(grid, characters) for grid in connected_grids(rules, self.tolerance))
        return tuple(table for table in tables if any(cell.lines for cell in table.cells))

    def _table(self, grid: Grid, characters: Sequence[TextCharacter | None]) -> Table:
        tops, lefts, areas = grid.tops, grid.lefts, grid.cells()
        owners = {
            (row, column): place
            for place, area in enumerate(areas)
            for row in area.rows
            for column in area.columns
        }
        contents: list[list[TextCharacter | None]] = [[] for _ in areas]
        before: int | None = None
        for character in characters:
            if character is None:
                before = None
                continue
            x, y = character.rectangle.center
            field_place = (bisect_right(tops, y) - 1, bisect_right(lefts, x) - 1)
            place = owners.get(field_place)
            if place is not None:
                if place != before:
                    contents[place].append(None)
                contents[place].append(character)
            before = place
        cells = tuple(
            TableCell(
                area.rows,
                area.columns,
                area.rectangle,
                with_columns_from_right(self.line_builder.build(content)),
            )
            for area, content in zip(areas, contents, strict=True)
        )
        return Table(len(tops) - 1, len(lefts) - 1, cells)

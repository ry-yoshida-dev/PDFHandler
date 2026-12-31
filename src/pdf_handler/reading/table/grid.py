from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, replace

from ...geometry import Rectangle
from .cell_area import CellArea
from .rule import Rule


@dataclass(frozen=True)
class Grid:
    """
    Rows and columns marked by lines that hang together.

    Attributes
    ----------
    rules : tuple[Rule, ...]
        The lines.
    tolerance : float
        How far lines may be off, in points.
    """

    rules: tuple[Rule, ...]
    tolerance: float

    @classmethod
    def find_connected(cls, rules: Sequence[Rule], tolerance: float) -> list[Grid]:
        """
        Group lines that hang together, and keep the groups that divide an area into cells.

        Parameters
        ----------
        rules : Sequence[Rule]
            Lines of a page.
        tolerance : float
            How far lines may miss each other, in points.

        Returns
        -------
        list[Grid]
            Grids with at least two fields, from top to bottom.
        """
        remaining = cls._joined(rules)
        grids: list[Grid] = []
        while remaining:
            group = [remaining.pop()]
            for rule in group:
                met = [other for other in remaining if rule.crosses(other, tolerance)]
                group += met
                found = set(met)
                remaining = [other for other in remaining if other not in found]
            grid = cls(tuple(group), tolerance)
            if (len(grid.tops) - 1) * (len(grid.lefts) - 1) >= 2:
                grids.append(grid)
        return sorted(grids, key=lambda grid: (grid.tops[0], grid.lefts[0]))

    @property
    def tops(self) -> list[float]:
        """
        Borders between rows.

        Returns
        -------
        list[float]
            Distances from the top of the page, rising, with the outer borders.
        """
        return self._merged(
            [rule.position for rule in self.rules if rule.is_horizontal], self.tolerance
        )

    @property
    def lefts(self) -> list[float]:
        """
        Borders between columns.

        Returns
        -------
        list[float]
            Distances from the left of the page, rising, with the outer borders.
        """
        return self._merged(
            [rule.position for rule in self.rules if not rule.is_horizontal], self.tolerance
        )

    def cells(self) -> list[CellArea]:
        """
        Divide the grid into cells, where fields without a line between them are one cell.

        Returns
        -------
        list[CellArea]
            Cells by row and column. Together they cover the grid without overlap.
        """
        tops, lefts = self.tops, self.lefts
        row_count, column_count = len(tops) - 1, len(lefts) - 1
        taken: set[tuple[int, int]] = set()
        areas: list[CellArea] = []
        for row in range(row_count):
            for column in range(column_count):
                if (row, column) in taken:
                    continue
                rows, columns = self._extent(row, column, tops, lefts, taken)
                taken.update((r, c) for r in rows for c in columns)
                rectangle = Rectangle(
                    lefts[columns.start], tops[rows.start], lefts[columns.stop], tops[rows.stop]
                )
                areas.append(CellArea(rows, columns, rectangle))
        return areas

    def _extent(
        self,
        row: int,
        column: int,
        tops: list[float],
        lefts: list[float],
        taken: set[tuple[int, int]],
    ) -> tuple[range, range]:
        def is_right_open(r: int, c: int) -> bool:
            return not self._is_drawn(False, lefts[c + 1], tops[r], tops[r + 1])

        def is_below_open(r: int, c: int) -> bool:
            return not self._is_drawn(True, tops[r + 1], lefts[c], lefts[c + 1])

        right = column + 1
        while (
            right < len(lefts) - 1 and (row, right) not in taken and is_right_open(row, right - 1)
        ):
            right += 1
        bottom = row + 1
        # A row belongs to the cell only if no line separates or divides it over the full width.
        while (
            bottom < len(tops) - 1
            and all((bottom, c) not in taken for c in range(column, right))
            and all(is_below_open(bottom - 1, c) for c in range(column, right))
            and all(is_right_open(bottom, c) for c in range(column, right - 1))
        ):
            bottom += 1
        return range(row, bottom), range(column, right)

    def _is_drawn(self, is_horizontal: bool, position: float, start: float, end: float) -> bool:
        middle = (start + end) / 2.0
        return any(
            rule.is_horizontal == is_horizontal
            and abs(rule.position - position) <= self.tolerance
            and rule.start <= middle <= rule.end
            for rule in self.rules
        )

    @staticmethod
    def _joined(rules: Sequence[Rule]) -> list[Rule]:
        # Many programs draw a border cell by cell. Joining the pieces leaves fewer to compare.
        joined: list[Rule] = []
        for rule in sorted(rules, key=lambda rule: (rule.is_horizontal, rule.position, rule.start)):
            last = joined[-1] if joined else None
            if (
                last is not None
                and (last.is_horizontal, last.position) == (rule.is_horizontal, rule.position)
                and rule.start <= last.end
            ):
                joined[-1] = replace(last, end=max(last.end, rule.end))
            else:
                joined.append(rule)
        return joined

    @staticmethod
    def _merged(positions: list[float], tolerance: float) -> list[float]:
        groups: list[list[float]] = []
        for position in sorted(positions):
            if groups and position - groups[-1][-1] <= tolerance:
                groups[-1].append(position)
            else:
                groups.append([position])
        return [sum(group) / len(group) for group in groups]

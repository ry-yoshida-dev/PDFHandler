from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import groupby

from .line import TextLine


@dataclass(frozen=True)
class ColumnSorter:
    """
    Puts columns of vertical text into reading order, from right to left.

    PDFium sorts texts that start at the same height from left to right, which is right for
    horizontal text but reverses vertical Japanese and Chinese.

    Attributes
    ----------
    start_tolerance : float
        How far apart columns may start and still be neighbors, in points. The default is the
        distance at which PDFium takes texts for one line.
    """

    start_tolerance: float = 1.0

    def sort(self, lines: Iterable[TextLine]) -> tuple[TextLine, ...]:
        """
        Sort neighboring columns.

        Parameters
        ----------
        lines : Iterable[TextLine]
            Lines in the order PDFium gives them.

        Returns
        -------
        tuple[TextLine, ...]
            The lines, where neighbors that run down from the same height are sorted.
        """
        groups: list[list[TextLine]] = []
        for is_column, neighbors in groupby(lines, self._may_run_down):
            for line in neighbors:
                if is_column and groups and self._is_beside(groups[-1][-1], line):
                    groups[-1].append(line)
                else:
                    groups.append([line])
        return tuple(line for group in groups for line in self._sorted_columns(group))

    def _is_beside(self, before: TextLine, line: TextLine) -> bool:
        return (
            self._may_run_down(before)
            and abs(before.rectangle.top - line.rectangle.top) <= self.start_tolerance
        )

    @staticmethod
    def _may_run_down(line: TextLine) -> bool:
        if len(line.characters) == 1:
            return True
        first, last = line.characters[0].rectangle, line.characters[-1].rectangle
        return line.is_vertical and last.center[1] > first.center[1]

    @staticmethod
    def _sorted_columns(group: list[TextLine]) -> list[TextLine]:
        # Single characters have no direction, and only follow the columns around them.
        if not any(line.is_vertical for line in group):
            return group
        return sorted(group, key=lambda line: line.rectangle.right, reverse=True)

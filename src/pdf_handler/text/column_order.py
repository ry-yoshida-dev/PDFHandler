from __future__ import annotations

from collections.abc import Iterable
from itertools import groupby

from .line import TextLine

# PDFium takes texts for one line when they start this close to each other, in points.
START_TOLERANCE = 1.0


def with_columns_from_right(lines: Iterable[TextLine]) -> tuple[TextLine, ...]:
    """
    Put columns of vertical text into reading order, from right to left.

    PDFium sorts texts that start at the same height from left to right, which is right for
    horizontal text but reverses vertical Japanese and Chinese.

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
    for is_column, neighbors in groupby(lines, _may_run_down):
        for line in neighbors:
            if is_column and groups and _is_beside(groups[-1][-1], line):
                groups[-1].append(line)
            else:
                groups.append([line])
    return tuple(line for group in groups for line in _sorted_columns(group))


def _sorted_columns(group: list[TextLine]) -> list[TextLine]:
    # Single characters have no direction, and only follow the columns around them.
    if not any(line.is_vertical for line in group):
        return group
    return sorted(group, key=lambda line: line.rectangle.right, reverse=True)


def _may_run_down(line: TextLine) -> bool:
    if len(line.characters) == 1:
        return True
    first, last = line.characters[0].rectangle, line.characters[-1].rectangle
    return line.is_vertical and last.center[1] > first.center[1]


def _is_beside(before: TextLine, line: TextLine) -> bool:
    return (
        _may_run_down(before) and abs(before.rectangle.top - line.rectangle.top) <= START_TOLERANCE
    )

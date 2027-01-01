import math

import pytest

from pdf_handler import (
    DocumentMetadata,
    Point,
    Rectangle,
    RenderingSettings,
    TextCharacter,
    TextLine,
    TextLineBuilder,
)
from pdf_handler.reading.text import ColumnSorter


def _character(text: str, left: float, top: float) -> TextCharacter:
    return TextCharacter(text, Rectangle(left, top, left + 10.0, top + 10.0), "F", 10.0)


def test_vertical_columns_become_lines() -> None:
    characters = [_character("縦", 100.0, 0.0), _character("書", 100.0, 10.0)]
    characters += [_character("二", 60.0, 0.0), _character("列", 60.0, 10.0)]
    lines = TextLineBuilder().build(characters)
    assert [line.text for line in lines] == ["縦書", "二列"]
    assert all(line.is_vertical for line in lines)


def test_only_columns_of_the_same_height_are_sorted() -> None:
    def column(text: str, left: float, top: float) -> TextLine:
        places = enumerate(text)
        return TextLine(tuple(_character(one, left, top + 10.0 * row) for row, one in places))

    row = TextLine((_character("a", 0.0, 0.0), _character("b", 10.0, 0.0)))
    upward = TextLine((_character("u", 0.0, 90.0), _character("p", 0.0, 80.0)))
    lines = [column("三四", 20.0, 0.0), column("二", 40.0, 0.0), column("一二", 60.0, 0.0)]
    lines += [column("五六", 20.0, 200.0), row, row, upward, upward]
    ordered = ColumnSorter().sort(lines)
    assert [line.text for line in ordered[:4]] == ["一二", "二", "三四", "五六"]
    assert ordered[4:] == (row, row, upward, upward)


def test_blank_ends_are_dropped() -> None:
    line = [_character(" ", 0.0, 0.0), _character("a", 10.0, 0.0), _character(" ", 20.0, 0.0)]
    lines = TextLineBuilder().build([*line, None, line[0], None, None])
    assert [found.text for found in lines] == ["a"]


def test_invalid_date_is_left_out() -> None:
    entries = {"Title": "t", "CreationDate": "yesterday", "ModDate": "D:20261399"}
    assert DocumentMetadata.from_entries(entries) == DocumentMetadata(title="t")


def test_invalid_values() -> None:
    for resolution in (0.0, math.inf, math.nan):
        with pytest.raises(ValueError, match="dots_per_inch"):
            RenderingSettings(resolution)
    for gap in (0.0, math.nan):
        with pytest.raises(ValueError, match="maximum_gap"):
            TextLineBuilder(gap)
    with pytest.raises(ValueError, match="at least one"):
        TextLine(())
    with pytest.raises(ValueError, match="at least one"):
        Rectangle.enclosing([])


def test_distance_between_points() -> None:
    assert Point(1.0, 2.0).distance(Point(4.0, -2.0)) == 5.0

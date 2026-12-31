import struct
from collections.abc import Sequence

import pytest

from pdf_handler import (
    PageRotation,
    PageSelection,
    PDFDocument,
    PDFMerger,
    PDFPage,
    Point,
    Quadrilateral,
    RecognizedLine,
    RecognizedPage,
    Rectangle,
    RenderingSettings,
    TextLayer,
)
from pdf_handler.writing.overlaying.blank_true_type import CHECKSUM_TARGET, blank_true_type

SETTINGS = RenderingSettings(dots_per_inch=144.0)


def _box(left: float, top: float, right: float, bottom: float) -> Quadrilateral:
    return Quadrilateral.from_coordinates(
        [[left, top], [right, top], [right, bottom], [left, bottom]]
    )


def _page(lines: Sequence[RecognizedLine], index: int = 0) -> RecognizedPage:
    return RecognizedPage(index, tuple(lines), SETTINGS.dots_per_inch)


def _assert_close(found: Rectangle, left: float, top: float, right: float, bottom: float) -> None:
    sides = (found.left, found.top, found.right, found.bottom)
    assert sides == pytest.approx((left, top, right, bottom), abs=1.5)


def _pixels(page: PDFPage) -> bytes:
    return page.render(SETTINGS).tobytes()


@pytest.mark.parametrize("rotation", list(PageRotation))
def test_text_is_found_where_it_was_recognized(report: bytes, rotation: PageRotation) -> None:
    scan = PDFMerger().merge([PageSelection(report, (2,), rotation)])
    lines = [
        RecognizedLine("請求書 No.12 \U00020bb7", _box(100, 100, 500, 140)),
        RecognizedLine("縦書きの列", _box(600, 200, 640, 600), is_vertical=True),
        RecognizedLine("次の列", _box(540, 200, 580, 500), is_vertical=True),
    ]
    result = TextLayer([_page(lines)]).add_to(scan)
    with PDFDocument(result) as document, PDFDocument(scan) as before:
        page = document.page(0)
        found = {line.text: line for line in page.lines()}
        assert _pixels(page) == _pixels(before.page(0))
    assert set(found) == {line.text for line in lines}
    _assert_close(found[lines[0].text].rectangle, 50, 50, 250, 70)
    _assert_close(found["縦書きの列"].rectangle, 300, 100, 320, 300)
    assert found["縦書きの列"].is_vertical
    assert not found[lines[0].text].is_vertical


def test_order_on_an_upright_page(report: bytes) -> None:
    lines = [
        RecognizedLine("見出し", _box(100, 100, 400, 140)),
        RecognizedLine("一列目の文", _box(600, 200, 640, 600), is_vertical=True),
        RecognizedLine("二列目の文", _box(540, 200, 580, 600), is_vertical=True),
    ]
    with PDFDocument(TextLayer([_page(lines, 2)]).add_to(report)) as document:
        assert document.page(2).text() == "見出し\n一列目の文\n二列目の文"
        assert document.metadata.title == "報告書"
        assert len(document.outline) == 2


def test_tilted_line(report: bytes) -> None:
    corners = Quadrilateral(Point(100, 100), Point(500, 140), Point(496, 180), Point(96, 140))
    result = TextLayer([_page([RecognizedLine("tilted words", corners)], 2)]).add_to(report)
    with PDFDocument(result) as document:
        (line,) = document.page(2).lines()
    assert line.text == "tilted words"
    first, last = line.characters[0].rectangle.center, line.characters[-1].rectangle.center
    assert (last[1] - first[1]) / (last[0] - first[0]) == pytest.approx(0.1, abs=0.02)


def test_many_characters_and_blank_lines(report: bytes) -> None:
    text = "".join(chr(0x4E00 + offset) for offset in range(250))
    lines = [
        RecognizedLine(text, _box(0, 100, 800, 110)),
        RecognizedLine(" \n", _box(0, 200, 800, 210)),
    ]
    with PDFDocument(TextLayer([_page(lines, 2)]).add_to(report)) as document:
        assert document.page(2).text() == text


def test_invalid_input(report: bytes) -> None:
    with pytest.raises(IndexError):
        TextLayer([_page([], 3)]).add_to(report)
    with pytest.raises(ValueError, match="page_index"):
        _page([], -1)
    with pytest.raises(ValueError, match="dots_per_inch"):
        RecognizedPage(0, (), 0.0)
    with pytest.raises(ValueError, match="four pairs"):
        Quadrilateral.from_coordinates([[0.0, 0.0]])


def test_font_file_adds_up() -> None:
    font = blank_true_type()
    assert len(font) % 4 == 0
    assert sum(struct.unpack(f">{len(font) // 4}I", font)) % 2**32 == CHECKSUM_TARGET


def test_blanks_inside_a_line_stay(report: bytes) -> None:
    line = RecognizedLine("\u3000東京\u3000太郎\t様\x07 ", _box(100, 100, 360, 140))
    with PDFDocument(TextLayer([_page([line], 2)]).add_to(report)) as document:
        assert document.page(2).text() == "東京\u3000太郎 様"

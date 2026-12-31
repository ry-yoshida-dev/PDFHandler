# reportlab leaves many arguments without a type.
# pyright: reportUnknownMemberType=false
import io
import math

import pytest
from reportlab.pdfgen.canvas import Canvas

from pdf_handler import PageRotation, PageSelection, PDFDocument, PDFMerger, TableFinder


def test_tables_with_merged_cells(tables: bytes) -> None:
    with PDFDocument(tables) as document:
        first, second = document.page(0).tables()
    assert (first.row_count, first.column_count) == (3, 3)
    assert first.texts() == [
        ["Name and unit", "Name and unit", "Price"],
        ["Apple", "kg", "100"],
        ["Two words", "", "100"],
    ]
    header, price = first.cells[0], first.cells[4]
    assert (header.rows, header.columns) == (range(1), range(2))
    assert (price.text, price.rows, price.columns) == ("100", range(1, 3), range(2, 3))
    area = first.rectangle
    assert (area.left, area.top, area.right, area.bottom) == pytest.approx(
        (50.0, 40.0, 350.0, 100.0), abs=1.0
    )
    assert second.texts() == [["a", "b"]]


def test_table_on_a_turned_page(tables: bytes) -> None:
    turned = PDFMerger().merge([PageSelection(tables, None, PageRotation.HALF)])
    with PDFDocument(turned) as document:
        assert document.page(0).tables()[-1].cells[-1].text == "Name and unit"


def test_page_without_tables(report: bytes) -> None:
    with PDFDocument(report) as document:
        assert all(page.tables() == () for page in document)


def test_invalid_finder() -> None:
    for value in (-1.0, math.inf):
        with pytest.raises(ValueError, match="tolerance"):
            TableFinder(tolerance=value)
        with pytest.raises(ValueError, match="maximum_thickness"):
            TableFinder(maximum_thickness=value)


def test_borders_drawn_cell_by_cell() -> None:
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=(800, 1100))
    canvas.setFont("Helvetica", 5)
    for row in range(40):
        for column in range(10):
            left, bottom = 20 + 76 * column, 1050 - 25 * row
            canvas.rect(left, bottom, 76, 25)
            canvas.drawString(left + 5, bottom + 10, f"{row}.{column}")
    canvas.save()
    with PDFDocument(buffer.getvalue()) as document:
        (table,) = document.page(0).tables()
    assert table.texts() == [[f"{row}.{column}" for column in range(10)] for row in range(40)]

# reportlab leaves many arguments without a type.
# pyright: reportUnknownMemberType=false
import io
from pathlib import Path

import pytest
from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen.canvas import Canvas

from pdf_handler import Quadrilateral, RecognizedLine, RecognizedPage, add_text_layer

PAGE_SIZE = (400.0, 600.0)


@pytest.fixture(scope="session")
def report() -> bytes:
    """Three pages: Latin text with an outline, Japanese text, and a red image."""
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiMin-W3"))
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=PAGE_SIZE)
    canvas.setTitle("報告書")
    canvas.setAuthor("Someone")
    canvas.bookmarkPage("first")
    canvas.addOutlineEntry("章", "first", 0)
    canvas.setFont("Helvetica", 20)
    canvas.drawString(50, 500, "Hello world")
    canvas.setFont("Times-Roman", 10)
    canvas.drawString(50, 400, "left")
    canvas.drawString(250, 400, "right")
    canvas.linkAbsolute("", "third", (50, 390, 100, 410))
    canvas.showPage()
    canvas.bookmarkPage("second")
    canvas.addOutlineEntry("節", "second", 1)
    canvas.setFont("HeiseiMin-W3", 12)
    canvas.drawString(50, 500, "日本語の文章")
    canvas.showPage()
    canvas.bookmarkPage("third")
    canvas.addOutlineEntry("付録", "third", 0)
    canvas.drawImage(ImageReader(Image.new("RGB", (30, 20), (255, 0, 0))), 100, 200, 150, 100)
    canvas.showPage()
    canvas.save()
    return buffer.getvalue()


@pytest.fixture
def report_path(report: bytes, tmp_path: Path) -> Path:
    path = tmp_path / "report.pdf"
    path.write_bytes(report)
    return path


@pytest.fixture(scope="session")
def vertical() -> bytes:
    """One page with two columns of vertical Japanese text, whose font is embedded.

    Without an embedded font, PDFium drops vertical text on machines that have no Japanese font.
    """
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=PAGE_SIZE)
    canvas.showPage()
    canvas.save()
    columns = [("縦書きの文章", 300.0), ("二列目", 250.0)]
    lines = [
        RecognizedLine(
            text,
            Quadrilateral.from_coordinates(
                [[left, 100], [left + 12, 100], [left + 12, 172], [left, 172]]
            ),
            is_vertical=True,
        )
        for text, left in columns
    ]
    return add_text_layer(buffer.getvalue(), [RecognizedPage(0, tuple(lines), 72.0)])


@pytest.fixture(scope="session")
def hyphenated() -> bytes:
    """One page with a word split over two lines."""
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=PAGE_SIZE)
    canvas.setFont("Helvetica", 12)
    canvas.drawString(50, 500, "This is an exam-")
    canvas.drawString(50, 486, "ple of a split word")
    canvas.save()
    return buffer.getvalue()


@pytest.fixture(scope="session")
def sideways() -> bytes:
    """One page whose text runs up, so that it is upright after a clockwise turn."""
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=PAGE_SIZE)
    canvas.rotate(90)
    canvas.setFont("Helvetica", 20)
    canvas.drawString(50, -100, "First line")
    canvas.drawString(50, -140, "Second line")
    canvas.save()
    return buffer.getvalue()


@pytest.fixture(scope="session")
def forms() -> tuple[bytes, bytes]:
    """Two files, each with a form field of the same name."""
    return _form("one"), _form("two")


def _form(value: str) -> bytes:
    buffer = io.BytesIO()
    canvas = Canvas(buffer, pagesize=PAGE_SIZE)
    canvas.acroForm.textfield(name="name", value=value, x=20, y=100, width=100, height=20)
    canvas.showPage()
    canvas.save()
    return buffer.getvalue()

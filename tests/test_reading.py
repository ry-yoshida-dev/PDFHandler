import io
import math
from pathlib import Path

import pikepdf
import pytest
from PIL import ImageOps

from pdf_handler import (
    OutlineEntry,
    PageRotation,
    PageSelection,
    PageSize,
    PDFDocument,
    PDFFormatError,
    PDFMerger,
    PDFPage,
    Rectangle,
    RenderingSettings,
    TextLineBuilder,
)


def test_open_from_path_and_bytes(report: bytes, report_path: Path) -> None:
    for source in (report, report_path):
        with PDFDocument(source) as document:
            assert len(document) == 3
            assert [page.index for page in document] == [0, 1, 2]
            assert document.page(0).size == PageSize(400.0, 600.0)


def test_open_failures(tmp_path: Path) -> None:
    with pytest.raises(PDFFormatError):
        PDFDocument(b"not a pdf")
    with pytest.raises(FileNotFoundError):
        PDFDocument(tmp_path / "missing.pdf")


def test_page_index_and_closing(report: bytes) -> None:
    document = PDFDocument(report)
    for index in (-1, 3):
        with pytest.raises(IndexError):
            document.page(index)
    page = document.page(0)
    document.close()
    document.close()
    with pytest.raises(ValueError, match="closed"):
        document.page(0)
    for read in (page.lines, page.text, page.tables, page.images, page.render):
        with pytest.raises(ValueError, match="closed"):
            read()
    assert page.size == PageSize(400.0, 600.0)


def test_metadata_and_outline(report: bytes) -> None:
    with PDFDocument(report) as document:
        assert document.metadata.title == "報告書"
        assert document.metadata.author == "Someone"
        assert document.metadata.created_at is not None
        assert document.outline == (
            OutlineEntry("章", 0, (OutlineEntry("節", 1),)),
            OutlineEntry("付録", 2),
        )


def test_lines_have_positions_and_fonts(report: bytes) -> None:
    with PDFDocument(report) as document:
        hello, left, right = document.page(0).lines()
    assert (hello.text, left.text, right.text) == ("Hello world", "left", "right")
    assert hello.characters[0].font_name == "Helvetica"
    assert hello.characters[0].font_size == pytest.approx(20.0)
    assert hello.rectangle.left == pytest.approx(50.0, abs=1.0)
    assert hello.rectangle.top < 100.0 < hello.rectangle.bottom
    assert right.rectangle.left == pytest.approx(250.0, abs=1.0)


def test_infinite_gap_keeps_columns_together(report: bytes) -> None:
    with PDFDocument(report) as document:
        lines = document.page(0).lines(TextLineBuilder(math.inf))
    assert len(lines) == 2
    assert lines[1].text.split() == ["left", "right"]


def test_japanese_text(report: bytes) -> None:
    with PDFDocument(report) as document:
        page = document.page(1)
        assert page.text() == "日本語の文章"
        assert not page.lines()[0].is_vertical


def test_vertical_text(vertical: bytes) -> None:
    with PDFDocument(vertical) as document:
        lines = document.page(0).lines()
    assert [line.text for line in lines] == ["縦書きの文章", "二列目"]
    assert all(line.is_vertical for line in lines)


def test_hyphen_at_the_end_of_a_line(hyphenated: bytes) -> None:
    with PDFDocument(hyphenated) as document:
        assert document.page(0).text() == "This is an exam-\nple of a split word"


def test_page_turned_upright(sideways: bytes) -> None:
    turned = PDFMerger().merge([PageSelection(sideways, None, PageRotation.CLOCKWISE)])
    with PDFDocument(turned) as document:
        first, second = document.page(0).lines()
    assert (first.text, second.text) == ("First line", "Second line")
    assert not first.is_vertical
    assert first.rectangle.left == pytest.approx(50.0, abs=2.0)
    assert first.rectangle.bottom <= second.rectangle.top + 5.0


def test_character_outside_the_basic_plane() -> None:
    with pikepdf.new() as pdf:
        page = pdf.add_blank_page(page_size=(200, 200))
        cmap = (
            b"/CIDInit /ProcSet findresource begin 12 dict begin begincmap /CMapName /X def "
            b"1 begincodespacerange <00> <FF> endcodespacerange "
            b"2 beginbfchar <41> <D842DFB7> <42> <0042> endbfchar endcmap end end"
        )
        font = pikepdf.Dictionary(
            Type=pikepdf.Name.Font,
            Subtype=pikepdf.Name.Type1,
            BaseFont=pikepdf.Name.Helvetica,
            ToUnicode=pdf.make_stream(cmap),
        )
        page.obj.Resources = pikepdf.Dictionary(Font=pikepdf.Dictionary(F1=font))
        page.obj.Contents = pdf.make_stream(b"BT /F1 20 Tf 50 100 Td (AB) Tj ET")
        buffer = io.BytesIO()
        pdf.save(buffer)
    with PDFDocument(buffer.getvalue()) as document:
        assert document.page(0).text() == "\U00020bb7B"


def test_images(report: bytes) -> None:
    with PDFDocument(report) as document:
        assert document.page(0).images() == ()
        (image,) = document.page(2).images()
    assert image.image.size == (30, 20)
    assert image.image.convert("RGB").getpixel((5, 5)) == (255, 0, 0)
    assert _sides(image.rectangle) == pytest.approx((100.0, 300.0, 250.0, 400.0))


def test_image_inside_nested_forms(report: bytes) -> None:
    # Placing a page on another puts its image into a form object, scaled to half its size.
    with pikepdf.open(io.BytesIO(report)) as source, pikepdf.new() as pdf:
        page = pdf.add_blank_page(page_size=(200, 300))
        page.add_overlay(source.pages[2], pikepdf.Rectangle(0, 0, 200, 300))
        buffer = io.BytesIO()
        pdf.save(buffer)
    with PDFDocument(buffer.getvalue()) as document:
        (image,) = document.page(0).images()
    assert _sides(image.rectangle) == pytest.approx((50.0, 150.0, 125.0, 200.0))


@pytest.mark.parametrize("rotation", list(PageRotation))
@pytest.mark.parametrize("is_cropped", [False, True])
def test_positions_match_the_rendered_page(
    report: bytes, rotation: PageRotation, is_cropped: bool
) -> None:
    with pikepdf.open(io.BytesIO(report)) as pdf:
        if is_cropped:
            pdf.pages[2].cropbox = pikepdf.Array([40, 70, 380, 560])
        buffer = io.BytesIO()
        pdf.save(buffer)
    rotated = PDFMerger().merge([PageSelection(buffer.getvalue(), (2,), rotation)])
    with PDFDocument(rotated) as document:
        page = document.page(0)
        assert page.rotation is rotation
        rendered = page.render(RenderingSettings(dots_per_inch=72.0))
        assert rendered.size == (round(page.size.width), round(page.size.height))
        (image,) = page.images()
    _, green, _ = rendered.split()
    # Everything but the red image is white.
    red_area = ImageOps.invert(green).getbbox()
    assert red_area is not None
    assert _sides(image.rectangle) == pytest.approx(red_area, abs=1.0)


def test_text_positions_follow_the_rotation(report: bytes) -> None:
    rotated = PDFMerger().merge([PageSelection(report, (0,), PageRotation.CLOCKWISE)])
    with PDFDocument(rotated) as document:
        lines = document.page(0).lines()
        ink = _ink(document.page(0))
    (hello,) = [line for line in lines if line.text == "Hello world"]
    assert hello.is_vertical
    assert ink[1] == pytest.approx(hello.rectangle.top, abs=3.0)


def test_rendering_modes(report: bytes) -> None:
    with PDFDocument(report) as document:
        page = document.page(2)
        assert page.render().mode == "RGB"
        gray = page.render(RenderingSettings(dots_per_inch=144.0, is_grayscale=True))
    assert (gray.mode, gray.size) == ("L", (800, 1200))


def _sides(rectangle: Rectangle) -> tuple[float, float, float, float]:
    return rectangle.left, rectangle.top, rectangle.right, rectangle.bottom


def _ink(page: PDFPage) -> tuple[int, int, int, int]:
    gray = page.render(RenderingSettings(dots_per_inch=72.0, is_grayscale=True))
    area = ImageOps.invert(gray).getbbox()
    assert area is not None
    return area


@pytest.mark.parametrize(
    ("rotation", "expected"),
    [
        (PageRotation.NONE, (100, 300, 250, 400)),
        (PageRotation.CLOCKWISE, (200, 100, 300, 250)),
        (PageRotation.HALF, (150, 200, 300, 300)),
        (PageRotation.COUNTERCLOCKWISE, (300, 150, 400, 300)),
    ],
)
def test_places_on_turned_pages(
    report: bytes, rotation: PageRotation, expected: tuple[float, float, float, float]
) -> None:
    # The image is 100 right of and 200 above the lower left corner, and 150 by 100 large.
    turned = PDFMerger().merge([PageSelection(report, (2,), rotation)])
    with PDFDocument(turned) as document:
        area = document.page(0).images()[0].rectangle
    assert (area.left, area.top, area.right, area.bottom) == pytest.approx(expected, abs=0.01)

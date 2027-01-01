from pathlib import Path

import pytest
import reportlab
from PIL import ExifTags, Image

from pdf_handler import (
    Block,
    DocumentComposer,
    DocumentMetadata,
    FontFile,
    Heading,
    ImageComposer,
    OutlineEntry,
    PageBreak,
    PageLayout,
    PaperSize,
    Paragraph,
    PDFDocument,
    Picture,
    TextTable,
    Typography,
)

FONT = FontFile(Path(reportlab.__file__).parent / "fonts" / "Vera.ttf")


def test_document_can_be_read_back() -> None:
    metadata = DocumentMetadata(title="Report", author="Someone")
    composer = DocumentComposer(FONT, PageLayout(is_numbered=True), metadata=metadata)
    content = composer.compose(
        [
            Heading("Results"),
            Paragraph("Less < more & <b>plain</b>\nsecond line"),
            Heading("Details", 2),
            TextTable((("Name", "Value"), ("a", "1"), ("b", "")), (3.0, 1.0)),
            PageBreak(),
            Heading("Appendix"),
            Picture(Image.new("RGB", (40, 20), (0, 0, 255)), 0.5),
        ]
    )
    with PDFDocument(content) as document:
        assert document.metadata == metadata
        assert document.outline == (
            OutlineEntry("Results", 0, (OutlineEntry("Details", 0),)),
            OutlineEntry("Appendix", 1),
        )
        first, second = document
        lines = [line.text for line in first.lines()]
        assert lines[:3] == ["Results", "Less < more & <b>plain</b>", "second line"]
        assert lines[-1] == "1"
        assert first.lines()[-1].rectangle.top > first.size.height - PageLayout().margin_points
        (table,) = first.tables()
        assert table.texts() == [["Name", "Value"], ["a", "1"], ["b", ""]]
        (picture,) = second.images()
        space = second.size.width - 2 * PageLayout().margin_points
        assert picture.rectangle.width == pytest.approx(space / 2, rel=0.01)
        assert picture.rectangle.height == pytest.approx(space / 4, rel=0.01)


def test_long_content_flows_over_pages() -> None:
    layout = PageLayout(PaperSize.A5, is_landscape=True)
    rows = (("Number", "Square"), *((str(n), str(n * n)) for n in range(60)))
    content = DocumentComposer(FONT, layout).compose([Paragraph("word " * 800), TextTable(rows)])
    with PDFDocument(content) as document:
        assert len(document) > 3
        size = document.page(0).size
        assert (size.width, size.height) == pytest.approx((595.3, 419.5), abs=0.1)
        assert document.page(len(document) - 1).tables()[0].texts()[0] == ["Number", "Square"]


def test_high_picture_fits_on_a_page() -> None:
    content = DocumentComposer(FONT).compose([Picture(Image.new("L", (10, 1000)))])
    with PDFDocument(content) as document:
        assert len(document) == 1


def test_unusable_input(tmp_path: Path) -> None:
    composer = DocumentComposer(FONT)
    with pytest.raises(ValueError, match="lacks these characters: 語"):
        composer.compose([Paragraph("a 語")])
    with pytest.raises(ValueError, match="at least one"):
        composer.compose([])
    with pytest.raises(ValueError, match="does not fit"):
        composer.compose([TextTable((("line\n" * 200,),))])
    with pytest.raises(FileNotFoundError):
        composer.compose([Picture(tmp_path / "missing.png")])
    with pytest.raises(FileNotFoundError):
        DocumentComposer(FontFile(tmp_path / "missing.ttf")).compose([PageBreak()])
    broken = tmp_path / "broken.ttf"
    broken.write_bytes(b"no font at all")
    with pytest.raises(ValueError, match="TrueType"):
        DocumentComposer(FontFile(broken)).compose([PageBreak()])


def test_invalid_blocks_and_settings() -> None:
    with pytest.raises(ValueError, match="blank"):
        Heading(" ")
    with pytest.raises(ValueError, match="level"):
        Heading("a", 0)
    with pytest.raises(ValueError, match="same length"):
        TextTable((("a", "b"), ("c",)))
    with pytest.raises(ValueError, match="column_shares"):
        TextTable((("a", "b"),), (1.0,))
    with pytest.raises(ValueError, match="width_share"):
        Picture(Path("a.png"), 1.5)
    with pytest.raises(ValueError, match="margin"):
        PageLayout(margin=200.0)
    with pytest.raises(ValueError, match="font_size"):
        Typography(0.0)


def test_images_become_pages(tmp_path: Path) -> None:
    path = tmp_path / "scan.png"
    noise = Image.effect_noise((60, 40), 80.0).convert("RGB")
    noise.save(path)
    content = ImageComposer(144.0).compose([path, noise.rotate(90, expand=True)])
    with PDFDocument(content) as document:
        first, second = document
        assert (first.size.width, first.size.height) == pytest.approx((30.0, 20.0))
        assert (second.size.width, second.size.height) == pytest.approx((20.0, 30.0))
        (image,) = first.images()
        assert image.image.convert("RGB").tobytes() == noise.tobytes()
    with pytest.raises(ValueError, match="at least one"):
        ImageComposer(144.0).compose([])
    with pytest.raises(ValueError, match="dots_per_inch"):
        ImageComposer(0.0).compose([path])
    with pytest.raises(FileNotFoundError):
        ImageComposer(144.0).compose([tmp_path / "missing.png"])


def test_photos_stand_upright_and_transparency_is_white(tmp_path: Path) -> None:
    photo = tmp_path / "photo.jpg"
    orientation = Image.Exif()
    orientation[ExifTags.Base.Orientation] = 6
    Image.new("RGB", (60, 40)).save(photo, exif=orientation)
    clear = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
    with PDFDocument(ImageComposer(72.0).compose([photo, clear])) as document:
        size = document.page(0).size
        assert (size.width, size.height) == (40.0, 60.0)
        assert document.page(1).render().getpixel((10, 10)) == (255, 255, 255)
    content = DocumentComposer(FONT).compose([Picture(photo), Picture(clear)])
    with PDFDocument(content) as document:
        area = document.page(0).images()[0].rectangle
        assert area.width / area.height == pytest.approx(2 / 3)


@pytest.mark.parametrize(
    "follower",
    [Paragraph("word " * 3000), TextTable(tuple((str(n), "x") for n in range(150)))],
    ids=["paragraph", "table"],
)
def test_heading_stays_on_the_page_before_long_content(follower: Paragraph | TextTable) -> None:
    content = DocumentComposer(FONT).compose([Paragraph("line\n" * 20), Heading("Title"), follower])
    with PDFDocument(content) as document:
        assert document.outline == (OutlineEntry("Title", 0),)
        first = document.page(0)
        assert first.lines()[-1].rectangle.bottom > first.size.height * 0.85


@pytest.mark.parametrize(
    "follower",
    [
        Paragraph("word " * 100),
        TextTable((("a", "b"), ("c", "d"))),
        Picture(Image.new("L", (100, 20))),
        Heading("Below", 2),
    ],
    ids=["paragraph", "table", "picture", "heading"],
)
def test_heading_is_never_left_alone(follower: Paragraph | TextTable | Picture | Heading) -> None:
    is_moved: set[bool] = set()
    for count in range(30, 45):
        blocks: list[Block] = [
            Paragraph("line\n" * count),
            Heading("Title"),
            follower,
            Paragraph("end"),
        ]
        with PDFDocument(DocumentComposer(FONT).compose(blocks)) as document:
            page_index = document.outline[0].page_index
            assert page_index is not None
            page = document.page(page_index)
            assert page.lines()[-1].text != "Title" or page.images()
            is_moved.add(page_index == 1)
    assert is_moved == {False, True}


def test_heading_higher_than_a_page() -> None:
    heading = Heading("word " * 1000)
    documents: list[list[Block]] = [[heading], [heading, Paragraph("end")]]
    for blocks in documents:
        with PDFDocument(DocumentComposer(FONT).compose(blocks)) as document:
            assert len(document) > 1
            assert [entry.page_index for entry in document.outline] == [0]


def test_every_page_of_a_tiff_file(tmp_path: Path) -> None:
    path = tmp_path / "scan.tif"
    pages = [Image.new("RGB", (20 + 10 * n, 20), (80 * n, 0, 0)) for n in range(3)]
    pages[0].save(path, save_all=True, append_images=pages[1:])
    with PDFDocument(ImageComposer(72.0).compose([path])) as document:
        assert [page.size.width for page in document] == [20.0, 30.0, 40.0]
        assert document.page(2).render().getpixel((5, 5)) == (160, 0, 0)


def test_previews_in_a_tiff_file_are_left_out(tmp_path: Path) -> None:
    path = tmp_path / "scan.tif"
    preview = Image.new("L", (10, 10))
    preview.encoderinfo = {"tiffinfo": {ExifTags.Base.NewSubfileType: 1}}
    Image.new("L", (40, 40)).save(path, save_all=True, append_images=[preview])
    with PDFDocument(ImageComposer(72.0).compose([path])) as document:
        assert [page.size.width for page in document] == [40.0]


@pytest.mark.parametrize("mode", ["I;16", "I"])
def test_deep_gray_keeps_its_brightness(tmp_path: Path, mode: str) -> None:
    path = tmp_path / "gray.tif"
    image = Image.new(mode, (20, 20), 30000)
    image.save(path)
    with PDFDocument(ImageComposer(72.0).compose([path, image])) as document:
        for page in document:
            assert page.render().getpixel((10, 10)) == pytest.approx((117, 117, 117), abs=1)


def test_print_colors_and_undefined_ones(tmp_path: Path) -> None:
    path = tmp_path / "print.jpg"
    orientation = Image.Exif()
    orientation[ExifTags.Base.Orientation] = 6
    image = Image.new("CMYK", (30, 20), (0, 255, 255, 0))
    image.save(path, exif=orientation)
    with PDFDocument(ImageComposer(72.0).compose([path, image])) as document:
        assert [page.size.width for page in document] == [20.0, 30.0]
        for page in document:
            assert page.render().getpixel((10, 10)) == pytest.approx((255, 0, 0), abs=3)
    with pytest.raises(ValueError, match="range of colors"):
        ImageComposer(72.0).compose([Image.new("F", (20, 20))])


@pytest.mark.parametrize(
    ("paper", "width", "height"),
    [
        # ISO 216 A sizes, JIS B sizes and US letter of 8.5 by 11 inches, in millimeters.
        (PaperSize.A3, 297.0, 420.0),
        (PaperSize.A4, 210.0, 297.0),
        (PaperSize.A5, 148.0, 210.0),
        (PaperSize.B4, 257.0, 364.0),
        (PaperSize.B5, 182.0, 257.0),
        (PaperSize.LETTER, 215.9, 279.4),
    ],
)
def test_pages_have_the_size_of_the_paper(paper: PaperSize, width: float, height: float) -> None:
    layout = PageLayout(paper, margin=0.0)
    with PDFDocument(DocumentComposer(FONT, layout).compose([Paragraph("a")])) as document:
        size = document.page(0).size
    assert size.width / 72.0 * 25.4 == pytest.approx(width, abs=0.01)
    assert size.height / 72.0 * 25.4 == pytest.approx(height, abs=0.01)


def test_images_cover_their_page_exactly() -> None:
    image = Image.new("RGB", (60, 40), (0, 0, 255))
    with PDFDocument(ImageComposer(72.0).compose([image])) as document:
        area = document.page(0).images()[0].rectangle
    assert (area.left, area.top, area.right, area.bottom) == pytest.approx((0, 0, 60, 40))


def test_page_break_after_a_heading() -> None:
    blocks: list[Block] = [Heading("Title"), PageBreak(), Paragraph("text")]
    with PDFDocument(DocumentComposer(FONT).compose(blocks)) as document:
        assert [page.text() for page in document] == ["Title", "text"]


def test_headings_grow_toward_the_first_level() -> None:
    typography = Typography(font_size=10.0, heading_growth=1.5)
    blocks: list[Block] = [Heading(f"Level {level}", level) for level in range(1, 5)]
    content = DocumentComposer(FONT, typography=typography).compose([*blocks, Paragraph("text")])
    with PDFDocument(content) as document:
        sizes = [line.characters[0].font_size for line in document.page(0).lines()]
    assert sizes == pytest.approx([22.5, 15.0, 10.0, 10.0, 10.0])


@pytest.mark.parametrize("mode", ["La", "PA", "RGBa"])
def test_rare_transparent_modes_are_white_where_clear(mode: str) -> None:
    source = "LA" if mode == "La" else "RGBA"
    clear = Image.new(source, (20, 20), 0)
    clear.paste(Image.new(source, (10, 20), "black"), (0, 0))
    image = clear.convert("PA") if mode == "PA" else clear.convert(mode)
    with PDFDocument(ImageComposer(72.0).compose([image])) as document:
        page = document.page(0).render()
    scale = page.width // 20
    assert page.getpixel((5 * scale, 10 * scale)) == (0, 0, 0)
    assert page.getpixel((15 * scale, 10 * scale)) == (255, 255, 255)


def test_values_below_their_lowest() -> None:
    for rows in ((), ((),)):
        with pytest.raises(ValueError, match="at least one row"):
            TextTable(rows)
    with pytest.raises(ValueError, match="index"):
        FontFile(Path("font.ttc"), -1)
    for name in ("line_spacing", "heading_growth"):
        with pytest.raises(ValueError, match=name):
            Typography(**{name: 0.99})
    with pytest.raises(ValueError, match="page_index"):
        OutlineEntry("a", -1)

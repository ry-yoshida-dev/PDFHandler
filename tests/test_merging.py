import io
from datetime import UTC, datetime
from pathlib import Path

import pikepdf
import pytest

from pdf_handler import (
    DocumentMetadata,
    EncryptionSettings,
    OutlineEntry,
    PageRotation,
    PageSelection,
    PDFDocument,
    PDFFormatError,
    PDFMerger,
    PDFPasswordError,
)


def _texts(content: bytes, password: str | None = None) -> list[str]:
    with PDFDocument(content, password) as document:
        return [page.text() for page in document]


def test_merge_keeps_order_outline_and_metadata(report: bytes, report_path: Path) -> None:
    merged = PDFMerger().merge([PageSelection(report), PageSelection(report_path, (1,))])
    assert [text.split("\n")[0] for text in _texts(merged)] == [
        "Hello world",
        "日本語の文章",
        "",
        "日本語の文章",
    ]
    with PDFDocument(merged) as document:
        assert document.metadata.title == "報告書"
        assert document.outline[:2] == (
            OutlineEntry("章", 0, (OutlineEntry("節", 1),)),
            OutlineEntry("付録", 2),
        )
        assert len(document.outline) == 3


def test_reorder_and_repeat(report: bytes) -> None:
    content = PDFMerger().merge([PageSelection(report, (1, 0, 1))])
    assert [text[:3] for text in _texts(content)] == ["日本語", "Hel", "日本語"]


def test_dropped_pages_leave_the_file(report: bytes) -> None:
    # A link on the first page leads to the third, which must not come along unseen.
    content = PDFMerger().merge([PageSelection(report, (0,))])
    with pikepdf.open(io.BytesIO(content)) as pdf:
        images = [
            item
            for item in pdf.objects
            if isinstance(item, pikepdf.Stream) and item.get("/Subtype") == "/Image"
        ]
    assert images == []


def test_links_lead_to_the_copied_page(report: bytes) -> None:
    content = PDFMerger().merge([PageSelection(report, (2, 0))])
    with pikepdf.open(io.BytesIO(content)) as pdf:
        assert len(pdf.pages[1].obj.Annots) == 1  # pyright: ignore[reportArgumentType]


def test_rotation_adds_to_the_existing_one(report: bytes) -> None:
    once = PDFMerger().merge([PageSelection(report, (0,), PageRotation.HALF)])
    twice = PDFMerger().merge([PageSelection(once, None, PageRotation.COUNTERCLOCKWISE)])
    with PDFDocument(twice) as document:
        assert document.page(0).rotation is PageRotation.CLOCKWISE


def test_given_metadata_and_outline(report: bytes) -> None:
    metadata = DocumentMetadata(
        title="新しい", modified_at=datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
    )
    outline = (OutlineEntry("上", None, (OutlineEntry("下", 1),)),)
    content = PDFMerger(metadata, outline).merge([PageSelection(report)])
    with PDFDocument(content) as document:
        assert document.metadata == metadata
        assert document.outline == outline
    with PDFDocument(PDFMerger(outline=()).merge([PageSelection(report)])) as document:
        assert document.outline == ()


def test_encryption(report: bytes) -> None:
    settings = EncryptionSettings("owner", "ひらけ", is_printing_allowed=False)
    content = PDFMerger(encryption=settings).merge([PageSelection(report, (1,))])
    for password in ("ひらけ", "owner"):
        assert _texts(content, password) == ["日本語の文章"]
    with pikepdf.open(io.BytesIO(content), password="ひらけ") as pdf:
        assert not pdf.allow.print_highres
        assert not pdf.allow.print_lowres
        assert pdf.allow.extract
        assert pdf.allow.modify_other
        assert pdf.allow.modify_annotation
    for wrong in (None, "wrong"):
        with pytest.raises(PDFPasswordError):
            PDFDocument(content, wrong)
        with pytest.raises(PDFPasswordError):
            PDFMerger().merge([PageSelection(content, password=wrong)])
    opened = PDFMerger().merge([PageSelection(content, password="ひらけ")])
    assert _texts(opened) == ["日本語の文章"]
    assert "owner" not in repr(settings)


def test_form_fields_of_the_same_name_stay_apart(forms: tuple[bytes, bytes]) -> None:
    content = PDFMerger().merge([PageSelection(form) for form in forms])
    with pikepdf.open(io.BytesIO(content)) as pdf:
        fields = pdf.acroform.fields
        assert len({field.fully_qualified_name for field in fields}) == 2
        assert sorted(str(field.obj.V) for field in fields) == ["one", "two"]


def test_save_over_a_source(report_path: Path) -> None:
    PDFMerger().save([PageSelection(report_path, (1,))], report_path)
    assert _texts(report_path.read_bytes()) == ["日本語の文章"]


def test_failures_leave_the_file_alone(report: bytes, tmp_path: Path) -> None:
    path = tmp_path / "out.pdf"
    path.write_bytes(b"before")
    one_page = PDFMerger().merge([PageSelection(report, (0,))])
    with pytest.raises(IndexError):
        PDFMerger().save([PageSelection(report, (3,))], path)
    with pytest.raises(IndexError, match=r"must lie in \[0, 1\), got 1"):
        PDFMerger().save([PageSelection(one_page, (1,))], path)
    with pytest.raises(IndexError, match="leads to page 3"):
        PDFMerger(outline=(OutlineEntry("x", 3),)).save([PageSelection(report)], path)
    with pytest.raises(PDFFormatError):
        PDFMerger().save([PageSelection(b"no")], path)
    with pytest.raises(ValueError, match="at least one"):
        PDFMerger().save([], path)
    assert path.read_bytes() == b"before"


def test_invalid_settings(report: bytes) -> None:
    for indices in ((), (-1,)):
        with pytest.raises(ValueError, match="page_indices"):
            PageSelection(report, indices)
    with pytest.raises(ValueError, match="must differ"):
        EncryptionSettings("same", "same")
    with pytest.raises(ValueError, match="must not be empty"):
        EncryptionSettings("")

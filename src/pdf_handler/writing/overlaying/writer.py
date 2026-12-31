from __future__ import annotations

import io
import unicodedata
from collections.abc import Sequence
from pathlib import Path

import pikepdf

from ...backends.pdfium import open_document
from ...backends.pikepdf import open_editable
from ...geometry import POINTS_PER_INCH, PageFrame, Point, Quadrilateral
from ...reading import read_frame
from .character_codes import CharacterCodes
from .invisible_font import InvisibleFont
from .placement import TextPlacement
from .recognized_line import RecognizedLine
from .recognized_page import RecognizedPage

INVISIBLE_MODE = 3


def add_text_layer(
    source: Path | bytes, pages: Sequence[RecognizedPage], password: str | None = None
) -> bytes:
    """
    Put invisible text over scanned pages, so that they can be searched and copied from.

    The pages look the same as before. Text that a page already has stays, so pages with text
    should be left out.

    Parameters
    ----------
    source : Path | bytes
        PDF file, or its content.
    pages : Sequence[RecognizedPage]
        Text recognized on some of its pages.
    password : str | None
        Password of an encrypted file.

    Returns
    -------
    bytes
        Content of the new PDF file, which is not encrypted.

    Raises
    ------
    IndexError
        If the document does not have one of the pages.
    FileNotFoundError
        If the file does not exist.
    PDFPasswordError
        If the password is missing or wrong.
    PDFFormatError
        If the data is not a readable PDF file.
    """
    frames = _frames(source, [page.page_index for page in pages], password)
    with open_editable(source, password) as pdf:
        codes = CharacterCodes()
        font = InvisibleFont(pdf, codes)
        for page, frame in zip(pages, frames, strict=True):
            _write_page(pdf.pages[page.page_index], page, frame, codes, font)
        font.finish()
        buffer = io.BytesIO()
        pdf.save(buffer)
    return buffer.getvalue()


def _frames(source: Path | bytes, indices: Sequence[int], password: str | None) -> list[PageFrame]:
    document = open_document(source, password)
    count = len(document)
    try:
        for index in indices:
            if index >= count:
                raise IndexError(f"page index must lie in [0, {count}), got {index}")
        return [read_frame(document[index]) for index in indices]
    finally:
        document.close()


def _write_page(
    target: pikepdf.Page,
    page: RecognizedPage,
    frame: PageFrame,
    codes: CharacterCodes,
    font: InvisibleFont,
) -> None:
    names = {
        True: target.add_resource(font.vertical, pikepdf.Name("/Font")),
        False: target.add_resource(font.horizontal, pikepdf.Name("/Font")),
    }
    scale = POINTS_PER_INCH / page.dots_per_inch
    texts: list[str] = []
    for line in page.lines:
        text = _cleaned(line.text)
        if text:
            placement = _placement(line, text, frame, scale)
            code = codes.encode(text).hex().upper()
            texts.append(f"{names[line.is_vertical]} 1 Tf {placement.operands()} Tm <{code}> Tj\n")
    # What the page itself sets, such as a scale, must not reach the added text.
    target.contents_add(b"q\n", prepend=True)
    content = f"\nQ\nq BT {INVISIBLE_MODE} Tr\n{''.join(texts)}ET Q\n"
    target.contents_add(content.encode("ascii"))


def _cleaned(text: str) -> str:
    # Python counts only the plain blank as printable, but Japanese text has wide ones.
    blanks = (
        " " if one.isspace() and unicodedata.category(one) != "Zs" else one for one in text.strip()
    )
    return "".join(one for one in blanks if one.isprintable() or one.isspace())


def _placement(line: RecognizedLine, text: str, frame: PageFrame, scale: float) -> TextPlacement:
    def stored(corner: Point) -> Point:
        return frame.stored(Point(corner.x * scale, corner.y * scale))

    corners = Quadrilateral(
        stored(line.corners.top_left),
        stored(line.corners.top_right),
        stored(line.corners.bottom_right),
        stored(line.corners.bottom_left),
    )
    if line.is_vertical:
        return TextPlacement.vertical(text, corners)
    return TextPlacement.horizontal(text, corners)

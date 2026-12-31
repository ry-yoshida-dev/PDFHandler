from __future__ import annotations

import unicodedata
from xml.sax.saxutils import escape

from reportlab import platypus
from reportlab.lib.colors import Color
from reportlab.lib.styles import ParagraphStyle

from ...geometry import PageSize
from .blocks import Block, Heading, PageBreak, Paragraph, Picture, TextTable
from .embedded_font import EmbeddedFont
from .image_content import ImageContent
from .typography import Typography

LINE_COLOR = Color(0.6, 0.6, 0.6)
HEADER_COLOR = Color(0.92, 0.92, 0.92)
LINE_WIDTH = 0.5


class HeadingFlowable(platypus.Paragraph):
    """
    A heading laid out by reportlab that remembers where it belongs in the outline.

    Parameters
    ----------
    heading : Heading
        The heading.
    style : ParagraphStyle
        How it is set.
    """

    def __init__(self, heading: Heading, style: ParagraphStyle) -> None:
        super().__init__(_markup(heading.text), style)
        self.heading: Heading = heading


class FlowableFactory:
    """
    Turns blocks into what reportlab lays out.

    Parameters
    ----------
    font : EmbeddedFont
        Font of all text.
    typography : Typography
        Sizes of the text.
    space : PageSize
        Space between the margins, in points.
    """

    def __init__(self, font: EmbeddedFont, typography: Typography, space: PageSize) -> None:
        self._font: EmbeddedFont = font
        self._typography: Typography = typography
        self._space: PageSize = space

    def create(self, block: Block) -> platypus.Flowable:
        """
        Turn one block.

        Parameters
        ----------
        block : Block
            The block.

        Returns
        -------
        platypus.Flowable
            What reportlab lays out.

        Raises
        ------
        ValueError
            If the font lacks a character.
        FileNotFoundError
            If an image does not exist.
        """
        match block:
            case Heading():
                size = self._typography.heading_size(block.level)
                self._font.require(block.text)
                return HeadingFlowable(block, self._style(block.text, size, is_heading=True))
            case Paragraph():
                return self._paragraph(block.text, self._typography.font_size * 0.6)
            case Picture():
                return self._picture(block)
            case TextTable():
                return self._table(block)
            case PageBreak():
                return platypus.PageBreak()

    def _paragraph(self, text: str, space_after: float) -> platypus.Paragraph:
        self._font.require(text)
        style = self._style(text, self._typography.font_size, space_after=space_after)
        return platypus.Paragraph(_markup(text), style)

    def _style(
        self, text: str, size: float, *, is_heading: bool = False, space_after: float = 0.0
    ) -> ParagraphStyle:
        # Lines of Chinese and Japanese may break between any two characters, others at blanks.
        is_wide = any(unicodedata.east_asian_width(character) in ("W", "F") for character in text)
        return ParagraphStyle(
            "text",
            fontName=self._font.name,
            fontSize=size,
            leading=size * self._typography.line_spacing,
            spaceBefore=size * 0.8 if is_heading else 0.0,
            spaceAfter=size * 0.4 if is_heading else space_after,
            keepWithNext=is_heading,
            wordWrap="CJK" if is_wide else None,
        )

    def _picture(self, picture: Picture) -> platypus.Image:
        content = ImageContent.load(picture.image)
        scale = min(
            picture.width_share * self._space.width / content.width,
            self._space.height / content.height,
        )
        # Rounding must not make an image a hair higher than the page.
        scale *= 0.999
        return platypus.Image(content.source, content.width * scale, content.height * scale)

    def _table(self, table: TextTable) -> platypus.Table:
        shares = table.column_shares or (1.0,) * len(table.rows[0])
        widths = [self._space.width * share / sum(shares) for share in shares]
        # The header is the first row; without one, nothing is shaded.
        header = [("BACKGROUND", (0, 0), (-1, 0), HEADER_COLOR)] if table.is_header_first else []
        style = platypus.TableStyle(
            [
                ("GRID", (0, 0), (-1, -1), LINE_WIDTH, LINE_COLOR),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                *header,
            ]
        )
        return platypus.Table(
            [[self._paragraph(text, 0.0) for text in row] for row in table.rows],
            colWidths=widths,
            repeatRows=1 if table.is_header_first else 0,
            style=style,
            spaceBefore=self._typography.font_size * 0.5,
            spaceAfter=self._typography.font_size,
        )


def _markup(text: str) -> str:
    return escape(text).replace("\n", "<br/>")

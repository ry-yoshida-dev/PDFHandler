# reportlab leaves the arguments of its layout methods without a type.
# pyright: reportUnknownMemberType=false
from __future__ import annotations

import unicodedata
from collections.abc import Sequence
from dataclasses import replace
from xml.sax.saxutils import escape

from reportlab import platypus
from reportlab.lib.colors import Color
from reportlab.lib.styles import ParagraphStyle

from ...geometry import PageSize
from .blocks import Block, Heading, PageBreak, Paragraph, Picture, TextTable
from .embedded_font import EmbeddedFont
from .heading_flowable import HeadingFlowable
from .image_content import ImageContent
from .typography import Typography

LINE_COLOR = Color(0.6, 0.6, 0.6)
HEADER_COLOR = Color(0.92, 0.92, 0.92)
LINE_WIDTH = 0.5
# Rounding must not make something a hair higher than the page.
FITTING_SHARE = 0.999
# reportlab does not leave a single line of a paragraph at the end of a page.
STARTING_LINES = 2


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

    def create(self, blocks: Sequence[Block]) -> list[platypus.Flowable]:
        """
        Turn blocks, keeping every heading on the page where what follows it starts.

        Parameters
        ----------
        blocks : Sequence[Block]
            The blocks.

        Returns
        -------
        list[platypus.Flowable]
            What reportlab lays out, one for each block.

        Raises
        ------
        ValueError
            If the font lacks a character.
        FileNotFoundError
            If an image does not exist.
        """
        flowables = [self._flowable(block) for block in blocks]
        # From the end, as a heading may be followed by headings that need space themselves.
        for place in reversed(range(len(blocks) - 1)):
            heading, follower = flowables[place], flowables[place + 1]
            if isinstance(heading, HeadingFlowable):
                gap = max(heading.getSpaceAfter(), follower.getSpaceBefore())
                start = self._start_height(blocks[place + 1], follower)
                needed = self._height(heading) + gap + start
                # What cannot share a page anyway is not worth a blank rest of one.
                if needed <= self._space.height * FITTING_SHARE:
                    heading.space_needed = needed
        return flowables

    def _start_height(self, block: Block, flowable: platypus.Flowable) -> float:
        match block:
            case Heading():
                needed = flowable.space_needed if isinstance(flowable, HeadingFlowable) else 0.0
                return needed or self._height(flowable)
            case Paragraph():
                leading = self._typography.font_size * self._typography.line_spacing
                return min(self._height(flowable), STARTING_LINES * leading)
            case TextTable():
                rows = block.rows[: 2 if block.is_header_first else 1]
                return self._height(self._table(replace(block, rows=rows)))
            case Picture():
                return self._height(flowable)
            case PageBreak():
                return 0.0

    def _height(self, flowable: platypus.Flowable) -> float:
        _, height = flowable.wrap(self._space.width, self._space.height)
        return height

    def _flowable(self, block: Block) -> platypus.Flowable:
        match block:
            case Heading():
                size = self._typography.heading_size(block.level)
                self._font.require(block.text)
                style = self._style(block.text, size, is_heading=True)
                return HeadingFlowable(_markup(block.text), style, heading=block)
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
            wordWrap="CJK" if is_wide else None,
        )

    def _picture(self, picture: Picture) -> platypus.Image:
        content = ImageContent.load(picture.image)
        scale = min(
            picture.width_share * self._space.width / content.width,
            self._space.height / content.height,
        )
        scale *= FITTING_SHARE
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

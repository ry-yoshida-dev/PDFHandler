from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

from ..assembly import PageSelection, PDFAssembler
from ..geometry import PageSize
from ..metadata import DocumentMetadata
from .blocks import Block
from .embedded_font import EmbeddedFont
from .flowables import FlowableFactory
from .font_file import FontFile
from .page_layout import PageLayout
from .page_template import PageFlow
from .typography import Typography


@dataclass(frozen=True)
class DocumentComposer:
    """
    Makes a new PDF file from headings, paragraphs, images and tables.

    Attributes
    ----------
    font : FontFile
        Font of all text, which must have every character used.
    layout : PageLayout
        Paper and margins.
    typography : Typography
        Sizes of the text.
    metadata : DocumentMetadata
        Title, author and other facts about the document.
    """

    font: FontFile
    layout: PageLayout = field(default_factory=PageLayout)
    typography: Typography = field(default_factory=Typography)
    metadata: DocumentMetadata = field(default_factory=DocumentMetadata)

    def compose(self, blocks: Sequence[Block]) -> bytes:
        """
        Lay out blocks from top to bottom on as many pages as they need.

        Parameters
        ----------
        blocks : Sequence[Block]
            At least one block.

        Returns
        -------
        bytes
            Content of the PDF file, with an outline of its headings.

        Raises
        ------
        ValueError
            If there is no block, the font is not TrueType or lacks a character, or a block does
            not fit on a page.
        FileNotFoundError
            If the font or an image does not exist.
        """
        if not blocks:
            raise ValueError("at least one block is needed")
        font = EmbeddedFont(self.font)
        size, margins = self.layout.size, 2.0 * self.layout.margin_points
        space = PageSize(size.width - margins, size.height - margins)
        factory = FlowableFactory(font, self.typography, space)
        flow = PageFlow(self.layout, font)
        content = flow.fill([factory.create(block) for block in blocks])
        return PDFAssembler(self.metadata, flow.outline()).assemble([PageSelection(content)])

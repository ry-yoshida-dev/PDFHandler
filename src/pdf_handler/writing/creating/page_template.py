from __future__ import annotations

import io

from reportlab import platypus
from reportlab.platypus.doctemplate import LayoutError

from ...information import OutlineEntry
from .drawing_canvas import DrawingCanvas
from .embedded_font import EmbeddedFont
from .heading_flowable import HeadingFlowable
from .page_layout import PageLayout

PAGE_NUMBER_SIZE = 9.0


class PageFlow(platypus.BaseDocTemplate):
    """
    Fills pages one after the other and notes on which page every heading lands.

    Parameters
    ----------
    layout : PageLayout
        Paper and margins.
    font : EmbeddedFont
        Font of the page numbers.
    """

    def __init__(self, layout: PageLayout, font: EmbeddedFont) -> None:
        self._buffer: io.BytesIO = io.BytesIO()
        self._layout: PageLayout = layout
        self._font: EmbeddedFont = font
        self._headings: list[tuple[int, OutlineEntry]] = []
        size, margin = layout.size, layout.margin_points
        super().__init__(self._buffer, pagesize=(size.width, size.height))
        frame = platypus.Frame(
            margin,
            margin,
            size.width - 2 * margin,
            size.height - 2 * margin,
            leftPadding=0,
            bottomPadding=0,
            rightPadding=0,
            topPadding=0,
        )
        self.addPageTemplates(platypus.PageTemplate(frames=[frame], onPageEnd=self._draw_number))

    def fill(self, flowables: list[platypus.Flowable]) -> bytes:
        """
        Lay out the content.

        Parameters
        ----------
        flowables : list[platypus.Flowable]
            The content.

        Returns
        -------
        bytes
            Content of a PDF file without outline.

        Raises
        ------
        ValueError
            If something, such as a row of a table, is higher than a page.
        """
        try:
            self.build(flowables)
        except LayoutError as error:
            raise ValueError(f"a block does not fit on a page: {error}") from error
        return self._buffer.getvalue()

    def outline(self) -> tuple[OutlineEntry, ...]:
        """
        Get the headings as an outline, once the pages are filled.

        Returns
        -------
        tuple[OutlineEntry, ...]
            Headings of the highest level, with those below them as children.
        """
        return _nested(self._headings)

    def afterFlowable(self, flowable: platypus.Flowable) -> None:  # noqa: N802
        """
        Note a heading; reportlab calls this for everything it has placed.

        Parameters
        ----------
        flowable : platypus.Flowable
            What was placed.
        """
        if isinstance(flowable, HeadingFlowable) and flowable.heading is not None:
            title = " ".join(flowable.heading.text.split())
            self._headings.append((flowable.heading.level, OutlineEntry(title, self.page - 1)))

    def _draw_number(self, canvas: DrawingCanvas, _: platypus.BaseDocTemplate) -> None:
        if self._layout.is_numbered:
            canvas.setFont(self._font.name, PAGE_NUMBER_SIZE)
            middle, height = self._layout.size.width / 2.0, self._layout.margin_points / 2.0
            canvas.drawCentredString(middle, height, str(canvas.getPageNumber()))


def _nested(headings: list[tuple[int, OutlineEntry]]) -> tuple[OutlineEntry, ...]:
    entries: list[OutlineEntry] = []
    position = 0
    while position < len(headings):
        level, entry = headings[position]
        end = position + 1
        while end < len(headings) and headings[end][0] > level:
            end += 1
        children = _nested(headings[position + 1 : end])
        entries.append(OutlineEntry(entry.title, entry.page_index, children))
        position = end
    return tuple(entries)

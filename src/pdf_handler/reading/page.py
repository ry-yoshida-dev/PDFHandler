from __future__ import annotations

from PIL import Image

from ..backends.pdfium import PDFIUM, PdfiumPage, PdfiumPageObject
from ..geometry import PageFrame, PageRotation, PageSize
from .embedded_image import EmbeddedImage
from .rendering_settings import RenderingSettings
from .table import Table, TableFinder
from .text import CharacterReader, ColumnSorter, TextLine, TextLineBuilder


class PDFPage:
    """
    A page of an open :class:`PDFDocument`, which gives no content after the document is closed.

    Parameters
    ----------
    page : PdfiumPage
        The page as PDFium gives it.
    index : int
        Position of the page in the document, from zero.
    """

    def __init__(self, page: PdfiumPage, index: int) -> None:
        self._page: PdfiumPage = page
        self._index: int = index
        self._frame: PageFrame = PageFrame.from_bounds(page.get_bbox(), page.get_rotation())

    @property
    def index(self) -> int:
        """
        Position of the page in the document.

        Returns
        -------
        int
            Position, from zero.
        """
        return self._index

    @property
    def size(self) -> PageSize:
        """
        Size of the page as it is shown.

        Returns
        -------
        PageSize
            Width and height in points.
        """
        return self._frame.size

    @property
    def rotation(self) -> PageRotation:
        """
        How the page is turned to show it. Positions already take it into account.

        Returns
        -------
        PageRotation
            The rotation.
        """
        return self._frame.rotation

    def lines(self, builder: TextLineBuilder | None = None) -> tuple[TextLine, ...]:
        """
        Read the lines of text with their positions.

        Parameters
        ----------
        builder : TextLineBuilder | None
            How characters are grouped into lines. ``None`` takes the default.

        Returns
        -------
        tuple[TextLine, ...]
            Lines in the order of the file, which is usually but not always the reading order.
            Empty for a scanned page without text.

        Raises
        ------
        ValueError
            If the document is closed.
        """
        text_page = self._open_page().get_textpage()
        characters = CharacterReader(text_page, self._frame).read()
        return ColumnSorter().sort((builder or TextLineBuilder()).build(characters))

    def text(self, builder: TextLineBuilder | None = None) -> str:
        """
        Read the text.

        Parameters
        ----------
        builder : TextLineBuilder | None
            How characters are grouped into lines. ``None`` takes the default.

        Returns
        -------
        str
            The lines, separated by line breaks.

        Raises
        ------
        ValueError
            If the document is closed.
        """
        return "\n".join(line.text for line in self.lines(builder))

    def tables(self, finder: TableFinder | None = None) -> tuple[Table, ...]:
        """
        Read the tables whose cells are divided by lines.

        Parameters
        ----------
        finder : TableFinder | None
            How tables are found. ``None`` takes the default.

        Returns
        -------
        tuple[Table, ...]
            Tables from top to bottom. Their text is also part of :meth:`lines`.

        Raises
        ------
        ValueError
            If the document is closed.
        """
        characters = list(CharacterReader(self._open_page().get_textpage(), self._frame).read())
        paths = self._open_page().get_objects([PDFIUM.raw.FPDF_PAGEOBJ_PATH])
        return (finder or TableFinder()).find(paths, self._frame, characters)

    def images(self) -> tuple[EmbeddedImage, ...]:
        """
        Extract the images placed on the page.

        Returns
        -------
        tuple[EmbeddedImage, ...]
            Images in the order they are drawn.

        Raises
        ------
        ValueError
            If the document is closed.
        """
        objects = self._open_page().get_objects([PDFIUM.raw.FPDF_PAGEOBJ_IMAGE])
        return tuple(
            EmbeddedImage(item.get_bitmap().to_pil().copy(), self._frame.shown(*_page_bounds(item)))
            for item in objects
        )

    def render(self, settings: RenderingSettings | None = None) -> Image.Image:
        """
        Draw the page.

        Parameters
        ----------
        settings : RenderingSettings | None
            How to draw it. ``None`` takes the default.

        Returns
        -------
        Image.Image
            The page as it is shown, in mode ``RGB``, or ``L`` when it is gray.

        Raises
        ------
        ValueError
            If the document is closed.
        """
        chosen = settings or RenderingSettings()
        bitmap = self._open_page().render(
            scale=chosen.scale,
            grayscale=chosen.is_grayscale,
            draw_annots=chosen.is_annotated,
            rev_byteorder=True,
        )
        # The image shares the memory of the bitmap, which is freed with it.
        return bitmap.to_pil().copy()

    def _open_page(self) -> PdfiumPage:
        if self._page.raw is None:
            raise ValueError("the document is closed")
        return self._page


def _page_bounds(item: PdfiumPageObject) -> tuple[float, float, float, float]:
    # Objects inside a form object are placed relative to it.
    bounds = item.get_bounds()
    container = item.container
    while container is not None:
        bounds = container.get_matrix().on_rect(*bounds)
        container = container.container
    return bounds

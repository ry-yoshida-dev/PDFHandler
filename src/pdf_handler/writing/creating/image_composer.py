from __future__ import annotations

import io
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from ...geometry import POINTS_PER_INCH
from ...information import DocumentMetadata
from ..merging import PageSelection, PDFMerger
from .drawing_canvas import DrawingCanvas
from .image_content import ImageContent


@dataclass(frozen=True)
class ImageComposer:
    """
    Makes a new PDF file with one page for each image, such as scans.

    Attributes
    ----------
    dots_per_inch : float
        Resolution of the images, positive, which sets the size of the pages.
    """

    dots_per_inch: float

    def __post_init__(self) -> None:
        if not (self.dots_per_inch > 0.0 and math.isfinite(self.dots_per_inch)):
            raise ValueError(f"dots_per_inch must be positive and finite, got {self.dots_per_inch}")

    def compose(self, images: Sequence[Path | Image.Image]) -> bytes:
        """
        Put images on pages of their size.

        A TIFF file with several pages gives all of them.

        Parameters
        ----------
        images : Sequence[Path | Image.Image]
            At least one file or image. JPEG files are taken over as they are, and others
            are compressed without loss, in colors of 8 bits. Transparent areas show the white of
            the page.

        Returns
        -------
        bytes
            Content of the PDF file.

        Raises
        ------
        ValueError
            If there is no image, or the colors of an image have no defined range.
        FileNotFoundError
            If an image does not exist.
        """
        if not images:
            raise ValueError("at least one image is needed")
        buffer = io.BytesIO()
        self._draw_pages(Canvas(buffer), images)
        return PDFMerger(DocumentMetadata()).merge([PageSelection(buffer.getvalue())])

    def _draw_pages(self, canvas: DrawingCanvas, images: Sequence[Path | Image.Image]) -> None:
        for image in images:
            for content in ImageContent.load_pages(image):
                width = content.width / self.dots_per_inch * POINTS_PER_INCH
                height = content.height / self.dots_per_inch * POINTS_PER_INCH
                canvas.setPageSize((width, height))
                canvas.drawImage(ImageReader(content.source), 0.0, 0.0, width, height, mask="auto")
                canvas.showPage()
        canvas.save()

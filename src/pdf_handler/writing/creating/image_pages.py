from __future__ import annotations

import io
import math
from collections.abc import Sequence
from pathlib import Path

from PIL import Image
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from ...geometry import POINTS_PER_INCH
from ...information import DocumentMetadata
from ..merging import PageSelection, PDFMerger
from .drawing_canvas import DrawingCanvas
from .image_content import ImageContent


def images_to_pdf(images: Sequence[Path | Image.Image], dots_per_inch: float) -> bytes:
    """
    Make a PDF file with one page for each image, such as scans.

    A TIFF file with several pages gives all of them.

    Parameters
    ----------
    images : Sequence[Path | Image.Image]
        At least one file or image. JPEG files are taken over as they are, and others
        are compressed without loss, in colors of 8 bits. Transparent areas show the white of
        the page.
    dots_per_inch : float
        Resolution of the images, positive, which sets the size of the pages.

    Returns
    -------
    bytes
        Content of the PDF file.

    Raises
    ------
    ValueError
        If there is no image, the resolution is not positive, or the colors of an image have no
        defined range.
    FileNotFoundError
        If an image does not exist.
    """
    if not images:
        raise ValueError("at least one image is needed")
    if not (dots_per_inch > 0.0 and math.isfinite(dots_per_inch)):
        raise ValueError(f"dots_per_inch must be positive and finite, got {dots_per_inch}")
    buffer = io.BytesIO()
    _draw_pages(Canvas(buffer), images, dots_per_inch)
    return PDFMerger(DocumentMetadata()).merge([PageSelection(buffer.getvalue())])


def _draw_pages(
    canvas: DrawingCanvas, images: Sequence[Path | Image.Image], dots_per_inch: float
) -> None:
    for image in images:
        for content in ImageContent.load_pages(image):
            width = content.width / dots_per_inch * POINTS_PER_INCH
            height = content.height / dots_per_inch * POINTS_PER_INCH
            canvas.setPageSize((width, height))
            canvas.drawImage(ImageReader(content.source), 0.0, 0.0, width, height, mask="auto")
            canvas.showPage()
    canvas.save()

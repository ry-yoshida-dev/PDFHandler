from __future__ import annotations

from ..geometry import PageFrame, PageRotation
from ..pdfium import PdfiumPage


def read_frame(page: PdfiumPage) -> PageFrame:
    """
    Get the visible area and rotation of a page.

    Parameters
    ----------
    page : PdfiumPage
        The page.

    Returns
    -------
    PageFrame
        Its area and rotation.
    """
    return PageFrame(*page.get_bbox(), PageRotation(page.get_rotation() % 360))

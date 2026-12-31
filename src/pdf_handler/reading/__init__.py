from .document import PDFDocument
from .embedded_image import EmbeddedImage
from .frame import read_frame
from .page import PDFPage

__all__ = [
    "EmbeddedImage",
    "PDFDocument",
    "PDFPage",
    "read_frame",
]

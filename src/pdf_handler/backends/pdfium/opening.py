from __future__ import annotations

from pathlib import Path

from ...errors import PDFFormatError, PDFPasswordError
from .document import PdfiumDocument
from .library import PDFIUM


def open_document(source: Path | bytes, password: str | None) -> PdfiumDocument:
    """
    Open a PDF file with PDFium.

    Parameters
    ----------
    source : Path | bytes
        File, or its content.
    password : str | None
        Password of an encrypted file.

    Returns
    -------
    PdfiumDocument
        The document, with its form fields loaded.

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    PDFPasswordError
        If the password is missing or wrong.
    PDFFormatError
        If the data is not a readable PDF file.
    """
    try:
        document = PDFIUM.PdfDocument(source, password=password)
    except PDFIUM.PdfiumError as error:
        # PDFium tells the reason by a code only.
        if getattr(error, "err_code", None) == PDFIUM.raw.FPDF_ERR_PASSWORD:
            raise PDFPasswordError("the password of the PDF file is missing or wrong") from error
        raise PDFFormatError(f"not a readable PDF file: {error}") from error
    document.init_forms()
    return document

from __future__ import annotations

import io
from pathlib import Path

import pikepdf

from ...errors import PDFFormatError, PDFPasswordError


def open_editable(source: Path | bytes, password: str | None) -> pikepdf.Pdf:
    """
    Open a PDF file for taking it apart or changing it.

    Parameters
    ----------
    source : Path | bytes
        File, or its content.
    password : str | None
        Password of an encrypted file.

    Returns
    -------
    pikepdf.Pdf
        The document, to be closed by the caller.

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
        return pikepdf.open(
            io.BytesIO(source) if isinstance(source, bytes) else source, password=password or ""
        )
    except pikepdf.PasswordError as error:
        raise PDFPasswordError("the password of the PDF file is missing or wrong") from error
    except pikepdf.PdfError as error:
        raise PDFFormatError(f"not a readable PDF file: {error}") from error

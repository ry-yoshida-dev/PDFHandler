from __future__ import annotations


class PDFPasswordError(ValueError):
    """A PDF file is encrypted, and the password is missing or wrong."""

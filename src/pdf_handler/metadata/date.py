from __future__ import annotations

from datetime import datetime

from pikepdf.models.metadata import decode_pdf_date, encode_pdf_date


def parse_date(text: str) -> datetime | None:
    """
    Read a date written the way PDF files do.

    Parameters
    ----------
    text : str
        Date such as ``D:20261231150716+09'00'``, where fields after the year may be missing.

    Returns
    -------
    datetime | None
        The date, with a time zone if the text has one. ``None`` if it is no valid date, which
        is common in real files.
    """
    try:
        return decode_pdf_date(text)
    except ValueError:
        return None


def format_date(date: datetime) -> str:
    """
    Write a date the way PDF files do.

    Parameters
    ----------
    date : datetime
        Date, with or without a time zone.

    Returns
    -------
    str
        The date, without fractions of a second.
    """
    return encode_pdf_date(date)

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime

from pikepdf.models.metadata import decode_pdf_date, encode_pdf_date


@dataclass(frozen=True)
class DocumentMetadata:
    """
    Facts about a document. Texts are empty where the file does not give them.

    Attributes
    ----------
    title : str
        Title.
    author : str
        Who wrote it.
    subject : str
        What it is about.
    keywords : str
        Keywords in one text, as the file has them.
    creator : str
        Program in which the original was made.
    producer : str
        Program that made the PDF file.
    created_at : datetime | None
        When it was made.
    modified_at : datetime | None
        When it was last changed.
    """

    title: str = ""
    author: str = ""
    subject: str = ""
    keywords: str = ""
    creator: str = ""
    producer: str = ""
    created_at: datetime | None = None
    modified_at: datetime | None = None

    @classmethod
    def from_entries(cls, entries: Mapping[str, str]) -> DocumentMetadata:
        """
        Read the metadata from the document information dictionary.

        Parameters
        ----------
        entries : Mapping[str, str]
            Its entries by their names in the file, such as ``Title``.

        Returns
        -------
        DocumentMetadata
            The metadata. A date that is not valid is left out.
        """
        return cls(
            title=entries.get("Title", ""),
            author=entries.get("Author", ""),
            subject=entries.get("Subject", ""),
            keywords=entries.get("Keywords", ""),
            creator=entries.get("Creator", ""),
            producer=entries.get("Producer", ""),
            created_at=cls._parse_date(entries.get("CreationDate", "")),
            modified_at=cls._parse_date(entries.get("ModDate", "")),
        )

    def entries(self) -> dict[str, str]:
        """
        Get the metadata as entries of the document information dictionary.

        Returns
        -------
        dict[str, str]
            Entries by their names in the file, without the empty ones.
        """
        entries = {
            "Title": self.title,
            "Author": self.author,
            "Subject": self.subject,
            "Keywords": self.keywords,
            "Creator": self.creator,
            "Producer": self.producer,
            "CreationDate": "" if self.created_at is None else encode_pdf_date(self.created_at),
            "ModDate": "" if self.modified_at is None else encode_pdf_date(self.modified_at),
        }
        return {name: value for name, value in entries.items() if value}

    @staticmethod
    def _parse_date(text: str) -> datetime | None:
        # Dates that are not valid are common in real files.
        try:
            return decode_pdf_date(text)
        except ValueError:
            return None

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from types import TracebackType
from typing import Self

from ..metadata import DocumentMetadata
from ..outline import OutlineEntry
from ..pdfium import PdfiumBookmark, open_document
from .page import PDFPage


class PDFDocument:
    """
    A PDF file opened for reading. Use it in a ``with`` statement, or close it.

    PDFium is not safe to call from several threads at once, not even for different documents.

    Parameters
    ----------
    source : Path | bytes
        File, or its content.
    password : str | None
        Password of an encrypted file, that of the user or of the owner.

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    PDFPasswordError
        If the password is missing or wrong.
    PDFFormatError
        If the data is not a readable PDF file.
    """

    def __init__(self, source: Path | bytes, password: str | None = None) -> None:
        self._document = open_document(source, password)
        self._page_count: int = len(self._document)
        self._is_closed: bool = False

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        error_type: type[BaseException] | None,
        error: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def __len__(self) -> int:
        return self._page_count

    def __iter__(self) -> Iterator[PDFPage]:
        return (self.page(index) for index in range(self._page_count))

    def close(self) -> None:
        """Free the file. Its pages must not be used afterwards."""
        if not self._is_closed:
            self._is_closed = True
            self._document.close()

    def page(self, index: int) -> PDFPage:
        """
        Load a page.

        Parameters
        ----------
        index : int
            Position of the page, from zero.

        Returns
        -------
        PDFPage
            The page.

        Raises
        ------
        IndexError
            If there is no such page.
        ValueError
            If the document is closed.
        """
        self._require_open()
        if not 0 <= index < self._page_count:
            raise IndexError(f"page index must lie in [0, {self._page_count}), got {index}")
        return PDFPage(self._document[index], index)

    @property
    def metadata(self) -> DocumentMetadata:
        """
        Title, author and other facts about the document.

        Returns
        -------
        DocumentMetadata
            The metadata.
        """
        self._require_open()
        return DocumentMetadata.from_entries(self._document.get_metadata_dict())

    @property
    def outline(self) -> tuple[OutlineEntry, ...]:
        """
        Outline shown beside the pages, also called bookmarks.

        Returns
        -------
        tuple[OutlineEntry, ...]
            Entries of the top level, with those below them as children.
        """
        self._require_open()
        entries, _ = _nested(list(self._document.get_toc()), 0, 0)
        return entries

    def _require_open(self) -> None:
        if self._is_closed:
            raise ValueError("the document is closed")


def _nested(
    bookmarks: list[PdfiumBookmark], position: int, level: int
) -> tuple[tuple[OutlineEntry, ...], int]:
    entries: list[OutlineEntry] = []
    while position < len(bookmarks) and bookmarks[position].level >= level:
        bookmark = bookmarks[position]
        destination = bookmark.get_dest()
        children, position = _nested(bookmarks, position + 1, bookmark.level + 1)
        page_index = None if destination is None else destination.get_index()
        entries.append(OutlineEntry(bookmark.get_title(), page_index, children))
    return tuple(entries), position

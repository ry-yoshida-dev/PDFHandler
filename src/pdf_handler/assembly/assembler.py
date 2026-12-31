from __future__ import annotations

import io
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import pikepdf

from ..errors import PDFFormatError, PDFPasswordError
from ..metadata import DocumentMetadata
from ..outline import OutlineEntry
from .encryption_settings import EncryptionSettings
from .page_selection import PageSelection


@dataclass(frozen=True)
class PDFAssembler:
    """
    Makes a PDF file from pages of others: merges, splits, extracts, reorders and rotates.

    Pages keep their text, images, form fields and annotations as they are.

    Attributes
    ----------
    metadata : DocumentMetadata | None
        Metadata of the new file. ``None`` takes that of the first source.
    outline : tuple[OutlineEntry, ...] | None
        Outline of the new file, with its page positions. ``None`` keeps the entries of the
        sources that lead to pages taken over, and an empty one leaves the outline out.
    encryption : EncryptionSettings | None
        Passwords of the new file. ``None`` leaves it open, even if a source was encrypted.
    """

    metadata: DocumentMetadata | None = None
    outline: tuple[OutlineEntry, ...] | None = None
    encryption: EncryptionSettings | None = None

    def assemble(self, selections: Sequence[PageSelection]) -> bytes:
        """
        Make a file in memory.

        Parameters
        ----------
        selections : Sequence[PageSelection]
            At least one selection, in the order of the new file.

        Returns
        -------
        bytes
            Content of the PDF file.

        Raises
        ------
        ValueError
            If there is no selection.
        IndexError
            If a source or the new file does not have a page that is asked for.
        FileNotFoundError
            If a source does not exist.
        PDFPasswordError
            If the password of a source is missing or wrong.
        PDFFormatError
            If a source is not a readable PDF file.
        """
        if not selections:
            raise ValueError("at least one selection is needed")
        with pikepdf.new() as target:
            for position, selection in enumerate(selections):
                with _opened(selection) as source:
                    if position == 0:
                        self._write_metadata(target, source)
                    self._add_pages(target, source, selection)
            if self.outline:
                _write_outline(target, self.outline)
            buffer = io.BytesIO()
            target.save(buffer, encryption=_encryption(self.encryption))
        return buffer.getvalue()

    def save(self, selections: Sequence[PageSelection], path: Path) -> None:
        """
        Make a file on disk.

        Parameters
        ----------
        selections : Sequence[PageSelection]
            At least one selection, in the order of the new file.
        path : Path
            File to write. It may be one of the sources, and is only touched once the new file
            is complete.

        Raises
        ------
        ValueError
            If there is no selection.
        IndexError
            If a source or the new file does not have a page that is asked for.
        FileNotFoundError
            If a source or the folder of ``path`` does not exist.
        PDFPasswordError
            If the password of a source is missing or wrong.
        PDFFormatError
            If a source is not a readable PDF file.
        """
        path.write_bytes(self.assemble(selections))

    def _write_metadata(self, target: pikepdf.Pdf, first: pikepdf.Pdf) -> None:
        if self.metadata is None:
            entries = {
                str(name).removeprefix("/"): str(value)
                for name, value in first.docinfo.items()
                if isinstance(value, pikepdf.String)
            }
        else:
            entries = self.metadata.entries()
        for name, value in entries.items():
            target.docinfo[f"/{name}"] = pikepdf.String(value)

    def _add_pages(
        self, target: pikepdf.Pdf, source: pikepdf.Pdf, selection: PageSelection
    ) -> None:
        count = len(source.pages)
        indices = range(count) if selection.page_indices is None else selection.page_indices
        for index in indices:
            if index >= count:
                raise IndexError(f"page index must lie in [0, {count}), got {index}")
        start = len(target.pages)
        target.add_pages_from(
            source, indices, outlines="preserve" if self.outline is None else "ignore"
        )
        for position in range(start, len(target.pages)):
            target.pages[position].rotate(selection.rotation.value, relative=True)


def _opened(selection: PageSelection) -> pikepdf.Pdf:
    source = selection.source
    try:
        return pikepdf.open(
            io.BytesIO(source) if isinstance(source, bytes) else source,
            password=selection.password or "",
        )
    except pikepdf.PasswordError as error:
        raise PDFPasswordError("the password of the PDF file is missing or wrong") from error
    except pikepdf.PdfError as error:
        raise PDFFormatError(f"not a readable PDF file: {error}") from error


def _write_outline(target: pikepdf.Pdf, entries: Sequence[OutlineEntry]) -> None:
    count = len(target.pages)
    with target.open_outline() as outline:
        outline.root.extend(_outline_item(entry, count) for entry in entries)


def _outline_item(entry: OutlineEntry, page_count: int) -> pikepdf.OutlineItem:
    if entry.page_index is not None and entry.page_index >= page_count:
        raise IndexError(
            f"outline entry {entry.title!r} leads to page {entry.page_index} of {page_count}"
        )
    item = pikepdf.OutlineItem(entry.title, entry.page_index)
    item.children.extend(_outline_item(child, page_count) for child in entry.children)
    return item


def _encryption(settings: EncryptionSettings | None) -> pikepdf.Encryption | bool:
    if settings is None:
        return False
    return pikepdf.Encryption(
        owner=settings.owner_password,
        user=settings.user_password,
        R=6,
        allow=pikepdf.Permissions(
            extract=settings.is_copying_allowed,
            modify_annotation=settings.is_editing_allowed,
            modify_assembly=settings.is_editing_allowed,
            modify_form=settings.is_editing_allowed,
            modify_other=settings.is_editing_allowed,
            print_lowres=settings.is_printing_allowed,
            print_highres=settings.is_printing_allowed,
        ),
    )

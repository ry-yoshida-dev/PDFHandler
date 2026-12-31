from __future__ import annotations

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFError, TTFont

from .font_file import FontFile


class EmbeddedFont:
    """
    A font made known to reportlab.

    Parameters
    ----------
    file : FontFile
        The font.

    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    ValueError
        If it is not a TrueType font.
    """

    def __init__(self, file: FontFile) -> None:
        if not file.path.is_file():
            raise FileNotFoundError(f"font file not found: {file.path}")
        # reportlab keeps fonts by name for the whole process.
        self.name: str = f"{file.path.resolve()}#{file.index}"
        try:
            font = TTFont(self.name, str(file.path), subfontIndex=file.index)
        except TTFError as error:
            raise ValueError(f"not a usable TrueType font: {error}") from error
        pdfmetrics.registerFont(font)
        self._characters: frozenset[int] = frozenset(font.face.charToGlyph)

    def require(self, text: str) -> None:
        """
        Make sure the font can show a text, instead of leaving empty boxes in the document.

        Parameters
        ----------
        text : str
            The text, where white space is not checked.

        Raises
        ------
        ValueError
            If characters are missing in the font.
        """
        missing = {
            character
            for character in text
            if not character.isspace() and ord(character) not in self._characters
        }
        if missing:
            raise ValueError(f"the font lacks these characters: {''.join(sorted(missing))}")

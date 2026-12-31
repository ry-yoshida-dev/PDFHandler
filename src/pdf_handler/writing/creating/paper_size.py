from __future__ import annotations

from enum import Enum


class PaperSize(Enum):
    """
    Common paper formats, with width and height in millimeters.

    Attributes
    ----------
    A3 : PaperSize
        ISO A3.
    A4 : PaperSize
        ISO A4.
    A5 : PaperSize
        ISO A5.
    B4 : PaperSize
        Japanese B4, which is larger than ISO B4.
    B5 : PaperSize
        Japanese B5, which is larger than ISO B5.
    LETTER : PaperSize
        North American letter.
    """

    A3 = (297.0, 420.0)
    A4 = (210.0, 297.0)
    A5 = (148.0, 210.0)
    B4 = (257.0, 364.0)
    B5 = (182.0, 257.0)
    LETTER = (215.9, 279.4)

    @property
    def width(self) -> float:
        """
        Width of the upright paper.

        Returns
        -------
        float
            Millimeters.
        """
        return self.value[0]

    @property
    def height(self) -> float:
        """
        Height of the upright paper.

        Returns
        -------
        float
            Millimeters.
        """
        return self.value[1]

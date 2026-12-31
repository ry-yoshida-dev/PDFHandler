from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Paragraph:
    """
    Running text.

    Attributes
    ----------
    text : str
        Plain text, where line breaks are kept.
    """

    text: str

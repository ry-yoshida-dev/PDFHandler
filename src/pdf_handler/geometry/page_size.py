from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PageSize:
    """
    Size of a page as it is shown, in points of 1/72 inch.

    Attributes
    ----------
    width : float
        Width after the rotation of the page.
    height : float
        Height after the rotation of the page.
    """

    width: float
    height: float

from __future__ import annotations

from enum import Enum


class PageRotation(Enum):
    """
    Clockwise rotation of a page, in degrees.

    Attributes
    ----------
    NONE : PageRotation
        Upright.
    CLOCKWISE : PageRotation
        A quarter turn to the right.
    HALF : PageRotation
        Upside down.
    COUNTERCLOCKWISE : PageRotation
        A quarter turn to the left.
    """

    NONE = 0
    CLOCKWISE = 90
    HALF = 180
    COUNTERCLOCKWISE = 270

    @property
    def is_sideways(self) -> bool:
        """
        Whether width and height change places.

        Returns
        -------
        bool
            ``True`` for quarter turns.
        """
        return self in (PageRotation.CLOCKWISE, PageRotation.COUNTERCLOCKWISE)

from __future__ import annotations

from dataclasses import dataclass

from .page_size import PageSize
from .rectangle import Rectangle
from .rotation import PageRotation


@dataclass(frozen=True)
class PageFrame:
    """
    Visible area and rotation of a page, which place its content on the page as it is shown.

    PDF files measure from the lower left corner of a page before it is cropped and rotated.

    Attributes
    ----------
    left : float
        Left side of the visible area, in the coordinates of the file.
    bottom : float
        Lower side.
    right : float
        Right side.
    top : float
        Upper side.
    rotation : PageRotation
        How the page is turned to show it.
    """

    left: float
    bottom: float
    right: float
    top: float
    rotation: PageRotation

    @property
    def size(self) -> PageSize:
        """
        Size of the page as it is shown.

        Returns
        -------
        PageSize
            The size.
        """
        width, height = self.right - self.left, self.top - self.bottom
        return PageSize(height, width) if self.rotation.is_sideways else PageSize(width, height)

    def shown(self, left: float, bottom: float, right: float, top: float) -> Rectangle:
        """
        Place an area of the file on the page as it is shown.

        Parameters
        ----------
        left : float
            Left side of the area, in the coordinates of the file.
        bottom : float
            Lower side.
        right : float
            Right side.
        top : float
            Upper side.

        Returns
        -------
        Rectangle
            The area.
        """
        match self.rotation:
            case PageRotation.NONE:
                return Rectangle(
                    left - self.left, self.top - top, right - self.left, self.top - bottom
                )
            case PageRotation.CLOCKWISE:
                return Rectangle(
                    bottom - self.bottom, left - self.left, top - self.bottom, right - self.left
                )
            case PageRotation.HALF:
                return Rectangle(
                    self.right - right, bottom - self.bottom, self.right - left, top - self.bottom
                )
            case PageRotation.COUNTERCLOCKWISE:
                return Rectangle(
                    self.top - top, self.right - right, self.top - bottom, self.right - left
                )

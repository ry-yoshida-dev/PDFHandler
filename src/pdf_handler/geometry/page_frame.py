from __future__ import annotations

from dataclasses import dataclass

from .page_size import PageSize
from .point import Point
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

    @classmethod
    def from_bounds(
        cls, bounds: tuple[float, float, float, float], rotation_degrees: int
    ) -> PageFrame:
        """
        Make a frame from what the file says about a page.

        Parameters
        ----------
        bounds : tuple[float, float, float, float]
            Left, lower, right and upper side of the visible area, in the coordinates of the file.
        rotation_degrees : int
            Clockwise rotation, a multiple of 90, which may be negative or above a full turn.

        Returns
        -------
        PageFrame
            The frame.
        """
        return cls(*bounds, PageRotation(rotation_degrees % 360))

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

    def stored(self, point: Point) -> Point:
        """
        Get where a place on the page as it is shown lies in the coordinates of the file.

        Parameters
        ----------
        point : Point
            Place on the shown page, measured from its upper left corner.

        Returns
        -------
        Point
            The same place, measured as the file does.
        """
        match self.rotation:
            case PageRotation.NONE:
                return Point(self.left + point.x, self.top - point.y)
            case PageRotation.CLOCKWISE:
                return Point(self.left + point.y, self.bottom + point.x)
            case PageRotation.HALF:
                return Point(self.right - point.x, self.bottom + point.y)
            case PageRotation.COUNTERCLOCKWISE:
                return Point(self.right - point.y, self.top - point.x)

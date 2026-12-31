from __future__ import annotations

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from itertools import pairwise

from ...backends.pdfium import PathAccess, PdfiumPageObject
from ...geometry import PageFrame, Rectangle
from .rule import Rule

# Lines that lean less than this many points count as straight.
LEANING_TOLERANCE: float = 0.5


@dataclass(frozen=True)
class RuleReader:
    """
    Finds the horizontal and vertical lines among drawn paths.

    Many programs draw lines as thin filled rectangles, which count as lines too.

    Attributes
    ----------
    frame : PageFrame
        Visible area and rotation of the page.
    maximum_thickness : float
        Thickest rectangle, in points, that is taken for a line.
    """

    frame: PageFrame
    maximum_thickness: float

    def read(self, paths: Iterable[PdfiumPageObject]) -> Iterator[Rule]:
        """
        Find the lines.

        Parameters
        ----------
        paths : Iterable[PdfiumPageObject]
            Paths of the page.

        Yields
        ------
        Rule
            A line. The same one may come several times.
        """
        for path in paths:
            access = PathAccess(path)
            is_filled, is_outlined = access.draw_mode()
            for corners in access.outlines():
                if is_outlined:
                    for (x, y), (next_x, next_y) in pairwise(corners):
                        yield from self._straight(
                            self.frame.shown(
                                min(x, next_x), min(y, next_y), max(x, next_x), max(y, next_y)
                            ),
                            LEANING_TOLERANCE,
                        )
                elif is_filled:
                    xs, ys = [x for x, _ in corners], [y for _, y in corners]
                    yield from self._straight(
                        self.frame.shown(min(xs), min(ys), max(xs), max(ys)), self.maximum_thickness
                    )

    @staticmethod
    def _straight(area: Rectangle, maximum_thickness: float) -> Iterator[Rule]:
        x, y = area.center
        if area.height <= maximum_thickness and area.height < area.width:
            yield Rule(True, y, area.left, area.right)
        elif area.width <= maximum_thickness and area.width < area.height:
            yield Rule(False, x, area.top, area.bottom)

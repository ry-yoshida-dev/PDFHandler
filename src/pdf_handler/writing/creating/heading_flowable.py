# reportlab leaves the arguments of its layout methods without a type.
# pyright: reportUnknownMemberType=false
from __future__ import annotations

from reportlab import platypus
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus.paraparser import ParaFrag

from .blocks import Heading


class HeadingFlowable(platypus.Paragraph):
    """
    A heading laid out by reportlab that remembers where it belongs in the outline.

    Attributes
    ----------
    heading : Heading | None
        The heading. ``None`` for the rest of one that is split over pages.
    space_needed : float
        Height that must be left on a page to start the heading there, in points. This is what
        keeps it together with the start of what follows.

    Parameters
    ----------
    text : str
        Text with the markup of reportlab.
    style : ParagraphStyle
        How it is set.
    bulletText : str | None
        Used by reportlab, which makes the parts of a split paragraph with this constructor.
    frags : list[ParaFrag] | None
        Used by reportlab like ``bulletText``.
    heading : Heading | None
        The heading.
    """

    def __init__(
        self,
        text: str,
        style: ParagraphStyle,
        bulletText: str | None = None,
        frags: list[ParaFrag] | None = None,
        heading: Heading | None = None,
    ) -> None:
        super().__init__(text, style, bulletText, frags)
        self.heading: Heading | None = heading
        self.space_needed: float = 0.0

    def wrap(self, aW: float, aH: float) -> tuple[float, float]:
        """
        Measure the heading, asking for more than is left if it should start on the next page.

        Parameters
        ----------
        aW : float
            Width left, in points.
        aH : float
            Height left, in points.

        Returns
        -------
        tuple[float, float]
            Width and height in points.
        """
        width, height = super().wrap(aW, aH)
        return width, height if aH >= self.space_needed else self.space_needed

    def split(self, aW: float, aH: float) -> list[platypus.Flowable]:
        """
        Divide a heading that is higher than the space left.

        Parameters
        ----------
        aW : float
            Width left, in points.
        aH : float
            Height left, in points.

        Returns
        -------
        list[platypus.Flowable]
            The parts, of which the first stands for the heading in the outline. Empty moves the
            heading to the next page.
        """
        if aH < self.space_needed:
            return []
        parts = super().split(aW, aH)
        if parts and isinstance(parts[0], HeadingFlowable):
            parts[0].heading = self.heading
        return parts

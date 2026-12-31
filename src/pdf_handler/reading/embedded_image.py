from __future__ import annotations

from dataclasses import dataclass

from PIL import Image

from ..geometry import Rectangle


@dataclass(frozen=True)
class EmbeddedImage:
    """
    An image placed on a page.

    Attributes
    ----------
    image : Image.Image
        Its pixels in the resolution stored in the file, without a transparency mask.
    rectangle : Rectangle
        Area it covers on the page as it is shown.
    """

    image: Image.Image
    rectangle: Rectangle

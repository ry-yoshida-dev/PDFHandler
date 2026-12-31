from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path

from PIL import ExifTags, Image, ImageOps

UPRIGHT = 1


@dataclass(frozen=True)
class ImageContent:
    """
    An image as reportlab takes it.

    Attributes
    ----------
    source : str | io.BytesIO
        Path of a file that is taken over as it is, or the content of a PNG file.
    width : int
        Width of the upright image in pixels.
    height : int
        Height of the upright image in pixels.
    """

    source: str | io.BytesIO
    width: int
    height: int

    @classmethod
    def load(cls, image: Path | Image.Image) -> ImageContent:
        """
        Prepare an image, turning photos upright that cameras store on their side.

        Parameters
        ----------
        image : Path | Image.Image
            File, or the image itself.

        Returns
        -------
        ImageContent
            The image.

        Raises
        ------
        FileNotFoundError
            If the file does not exist.
        """
        if isinstance(image, Image.Image):
            return cls._upright(image)
        if not image.is_file():
            raise FileNotFoundError(f"image file not found: {image}")
        with Image.open(image) as opened:
            if opened.getexif().get(ExifTags.Base.Orientation, UPRIGHT) == UPRIGHT:
                return cls(str(image), opened.width, opened.height)
            return cls._upright(opened)

    @classmethod
    def _upright(cls, image: Image.Image) -> ImageContent:
        upright = ImageOps.exif_transpose(image)
        content = io.BytesIO()
        upright.save(content, "PNG")
        content.seek(0)
        return cls(content, upright.width, upright.height)

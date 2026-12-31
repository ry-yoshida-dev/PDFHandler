from __future__ import annotations

import io
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from PIL import ExifTags, Image, ImageOps, ImageSequence
from PIL.TiffImagePlugin import TiffImageFile

UPRIGHT = 1
# Modes that both PNG files and reportlab take as they are.
COMMON_MODES = frozenset({"1", "L", "LA", "P", "RGB", "RGBA"})
# Steps of 16-bit gray for each step of 8-bit gray.
GRAY_STEPS = 257
# Bit of the TIFF tag ``NewSubfileType`` for smaller versions of another image, such as previews.
REDUCED_RESOLUTION = 1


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

        Of a file with several images, this is the first.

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
        ValueError
            If the colors of the image have no defined range.
        """
        if isinstance(image, Image.Image):
            return cls._upright(image)
        if not image.is_file():
            raise FileNotFoundError(f"image file not found: {image}")
        with Image.open(image) as opened:
            is_upright = opened.getexif().get(ExifTags.Base.Orientation, UPRIGHT) == UPRIGHT
            if is_upright and (opened.format == "JPEG" or opened.mode in COMMON_MODES):
                return cls(str(image), opened.width, opened.height)
            return cls._upright(opened)

    @classmethod
    def load_pages(cls, image: Path | Image.Image) -> Iterator[ImageContent]:
        """
        Prepare an image, or every page of a TIFF file.

        Parameters
        ----------
        image : Path | Image.Image
            File, or the image itself.

        Yields
        ------
        ImageContent
            An image. Smaller versions of a page, such as previews, are left out.

        Raises
        ------
        FileNotFoundError
            If the file does not exist.
        ValueError
            If the colors of the image have no defined range.
        """
        if isinstance(image, Path) and image.is_file():
            with Image.open(image) as opened:
                if isinstance(opened, TiffImageFile) and opened.n_frames > 1:
                    for page in ImageSequence.Iterator(opened):
                        kind = opened.tag_v2.get(ExifTags.Base.NewSubfileType, 0)
                        if not kind & REDUCED_RESOLUTION:
                            yield cls._upright(page)
                    return
        yield cls.load(image)

    @classmethod
    def _upright(cls, image: Image.Image) -> ImageContent:
        upright = _with_common_mode(ImageOps.exif_transpose(image))
        content = io.BytesIO()
        upright.save(content, "PNG")
        content.seek(0)
        return cls(content, upright.width, upright.height)


def _with_common_mode(image: Image.Image) -> Image.Image:
    match image.mode:
        case mode if mode in COMMON_MODES:
            return image
        case "I" | "I;16" | "I;16L" | "I;16B" | "I;16N":
            # Pillow would cut off everything above 255 instead of scaling it.
            deep = image.convert("I")
            return deep.point(lambda value: value * (1 / GRAY_STEPS)).convert("L")  # pyright: ignore[reportUnknownMemberType]
        case "F":
            raise ValueError("an image of floating point numbers has no defined range of colors")
        case "La":
            return image.convert("LA")
        case "PA" | "RGBa":
            return image.convert("RGBA")
        case _:
            return image.convert("RGB")

from __future__ import annotations

import pikepdf

from .blank_true_type import ASCENT, DESCENT, UNITS_PER_EM, blank_true_type
from .character_codes import CharacterCodes

FONT_NAME = "/Blank"
# Flag of fonts whose characters are not those of the standard Latin set.
SYMBOLIC_FLAG = 4


class InvisibleFont:
    """
    A font without shapes for the hidden text of a document.

    Parameters
    ----------
    pdf : pikepdf.Pdf
        Document that gets the font.
    codes : CharacterCodes
        Codes the text is written in.
    """

    def __init__(self, pdf: pikepdf.Pdf, codes: CharacterCodes) -> None:
        self._pdf: pikepdf.Pdf = pdf
        self._codes: CharacterCodes = codes
        self._shapes: pikepdf.Dictionary = pdf.make_indirect(pikepdf.Dictionary())
        self._unicode_map: pikepdf.Stream = pdf.make_stream(b"")
        self.horizontal: pikepdf.Object = self._font("/Identity-H")
        self.vertical: pikepdf.Object = self._font("/Identity-V")

    def finish(self) -> None:
        """Complete the font once every text is encoded."""
        self._unicode_map.write(self._codes.unicode_map())
        font_file = self._pdf.make_stream(blank_true_type())
        descriptor = pikepdf.Dictionary(
            Type=pikepdf.Name("/FontDescriptor"),
            FontName=pikepdf.Name(FONT_NAME),
            Flags=SYMBOLIC_FLAG,
            FontBBox=pikepdf.Array([0, DESCENT, UNITS_PER_EM, ASCENT]),
            ItalicAngle=0,
            Ascent=ASCENT,
            Descent=DESCENT,
            CapHeight=ASCENT,
            StemV=0,
            FontFile2=font_file,
        )
        widths = pikepdf.Array()
        for code, width in self._codes.widths():
            widths.append(code)
            widths.append(pikepdf.Array([width]))
        entries: dict[str, pikepdf.Object | int] = {
            "/Type": pikepdf.Name("/Font"),
            "/Subtype": pikepdf.Name("/CIDFontType2"),
            "/BaseFont": pikepdf.Name(FONT_NAME),
            "/CIDSystemInfo": pikepdf.Dictionary(
                Registry=pikepdf.String("Adobe"), Ordering=pikepdf.String("Identity"), Supplement=0
            ),
            "/FontDescriptor": self._pdf.make_indirect(descriptor),
            "/DW": UNITS_PER_EM,
            "/DW2": pikepdf.Array([ASCENT, -UNITS_PER_EM]),
            "/W": widths,
            # Every character has the one blank glyph.
            "/CIDToGIDMap": self._pdf.make_stream(bytes(2 * 2**16)),
        }
        for name, value in entries.items():
            self._shapes[name] = value

    def _font(self, encoding: str) -> pikepdf.Object:
        return self._pdf.make_indirect(
            pikepdf.Dictionary(
                Type=pikepdf.Name("/Font"),
                Subtype=pikepdf.Name("/Type0"),
                BaseFont=pikepdf.Name(FONT_NAME),
                Encoding=pikepdf.Name(encoding),
                DescendantFonts=pikepdf.Array([self._shapes]),
                ToUnicode=self._unicode_map,
            )
        )

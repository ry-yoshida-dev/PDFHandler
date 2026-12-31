# PDFHandler

## Overview

Typed reading, rendering and assembly of PDF files.

| Task | What it covers |
|---|---|
| Read | Lines and characters with positions and fonts, vertical Japanese text, tables with drawn lines, images, metadata, outline |
| Draw | Pages as Pillow images in any resolution |
| Make searchable | Invisible text over scanned pages, horizontal, vertical or tilted |
| Assemble | Merging, splitting, extracting, reordering and rotating pages, metadata, outline, encryption |

Positions are in points of 1/72 inch from the upper left corner of the page as it is shown, so
cropped and rotated pages need no extra handling. Recognizing the text of scanned pages is left
to other packages, such as [OCR](https://github.com/ry-yoshida-dev/OCR).

See [src/pdf_handler/](src/pdf_handler/README.md) for the code.

## Installation

Requires Python 3.12+.

```bash
uv sync
```

## Usage

```python
from pathlib import Path

from pdf_handler import PDFDocument, RenderingSettings

with PDFDocument(Path("report.pdf")) as document:
    print(document.metadata.title, len(document))
    for page in document:
        for line in page.lines():
            print(line.text, line.rectangle, line.characters[0].font_name)
        for table in page.tables():
            print(table.texts())
    document.page(0).render(RenderingSettings(dots_per_inch=200)).save("first.png")
```

```python
from pdf_handler import EncryptionSettings, PageRotation, PageSelection, PDFAssembler

assembler = PDFAssembler(encryption=EncryptionSettings("owner password", "user password"))
assembler.save(
    [
        PageSelection(Path("report.pdf")),
        PageSelection(Path("appendix.pdf"), (2, 0), PageRotation.CLOCKWISE),
    ],
    Path("merged.pdf"),
)
```

A scanned file becomes searchable with the text a recognition program found:

```python
from ocr import READER_PRESETS, TextReaderLoader

from pdf_handler import Quadrilateral, RecognizedLine, RecognizedPage, add_text_layer

reader = TextReaderLoader.load(READER_PRESETS.load("reader/japanese_small"))
settings = RenderingSettings(dots_per_inch=200)
pages: list[RecognizedPage] = []
with PDFDocument(Path("scan.pdf")) as document:
    for page in document:
        lines = tuple(
            RecognizedLine(
                line.text, Quadrilateral.from_coordinates(line.corners.tolist()), line.is_vertical
            )
            for line in reader.read(page.render(settings))
        )
        pages.append(RecognizedPage(page.index, lines, settings.dots_per_inch))
Path("searchable.pdf").write_bytes(add_text_layer(Path("scan.pdf"), pages))
```

PDFium, which reads the files, must not be called from several threads at once. It also skips
vertical text whose font is not embedded in the file when the machine has no Japanese font, as on
most Linux servers; installing one, such as Noto Sans CJK, helps.

## License

MIT. The libraries it uses are pypdfium2 (Apache-2.0 or BSD-3-Clause), pikepdf (MPL-2.0) and
Pillow (MIT-CMU).

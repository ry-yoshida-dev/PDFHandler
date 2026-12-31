# PDFHandler

## Overview

Typed reading, rendering and assembly of PDF files.

| Task | What it covers |
|---|---|
| Read | Lines and characters with positions and fonts, vertical Japanese text, images, metadata, outline |
| Draw | Pages as Pillow images in any resolution |
| Assemble | Merging, splitting, extracting, reordering and rotating pages, metadata, outline, encryption |

Positions are in points of 1/72 inch from the upper left corner of the page as it is shown, so
cropped and rotated pages need no extra handling. Scanned pages have no text until it is
recognized, which this package does not do.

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

PDFium, which reads the files, must not be called from several threads at once.

## License

MIT. The libraries it uses are pypdfium2 (Apache-2.0 or BSD-3-Clause), pikepdf (MPL-2.0) and
Pillow (MIT-CMU).

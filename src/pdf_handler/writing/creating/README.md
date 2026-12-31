# creating

## Overview

Makes new documents with reportlab.

## Components

| Component | Description |
|---|---|
| [composer.py](composer.py) | `DocumentComposer` lays out blocks on pages. |
| [blocks/](blocks/README.md) | What a document is made of. |
| [image_composer.py](image_composer.py) | `ImageComposer` makes one page for each image. |
| [image_content.py](image_content.py) | Prepares images, turning photos upright, and finds the pages of TIFF files. |
| [page_layout.py](page_layout.py) | `PageLayout`: paper, margins and page numbers. |
| [paper_size.py](paper_size.py) | `PaperSize`. |
| [typography.py](typography.py) | `Typography`: sizes of the text. |
| [font_file.py](font_file.py) | `FontFile`, a TrueType font on disk. |
| [embedded_font.py](embedded_font.py) | Makes a font known to reportlab and checks that it has every character. |
| [flowables.py](flowables.py) | Turns blocks into what reportlab lays out. |
| [heading_flowable.py](heading_flowable.py) | A heading that stays with what follows and knows its place in the outline. |
| [page_template.py](page_template.py) | Fills pages and collects the headings for the outline. |
| [drawing_canvas.py](drawing_canvas.py) | Complete types for the canvas of reportlab. |

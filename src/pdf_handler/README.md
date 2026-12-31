# pdf_handler

## Overview

PDF files with typed results: reading, rendering and assembly.

## Components

| Component | Description |
|---|---|
| [reading/](reading/README.md) | Opens files and gives their pages. |
| [text/](text/README.md) | Characters, and how they are grouped into lines. |
| [table/](table/README.md) | Finds tables by the lines between their cells. |
| [rendering/](rendering/README.md) | How pages are drawn. |
| [creation/](creation/README.md) | Makes new documents from text, images and tables. |
| [assembly/](assembly/README.md) | Makes files from pages of others. |
| [text_layer/](text_layer/README.md) | Puts recognized text over scanned pages, unseen but searchable. |
| [editing/](editing/README.md) | Opens files with pikepdf for taking them apart or changing them. |
| [metadata/](metadata/README.md) | Title, author and dates of a document. |
| [outline/](outline/README.md) | Entries of the outline. |
| [geometry/](geometry/README.md) | Positions, sizes and rotations on a page. |
| [errors/](errors/README.md) | What goes wrong when a file is opened. |
| [pdfium/](pdfium/README.md) | The only part that calls PDFium, whose Python binding has no types. |

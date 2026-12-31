# reading

## Overview

Opens files and gives their pages.

## Components

| Component | Description |
|---|---|
| [document.py](document.py) | `PDFDocument`, an open file. |
| [page.py](page.py) | `PDFPage`: text, images and drawing. |
| [frame.py](frame.py) | Reads the visible area and rotation of a page. |
| [embedded_image.py](embedded_image.py) | `EmbeddedImage`, an image with its place on the page. |
| [rendering_settings.py](rendering_settings.py) | `RenderingSettings`: resolution, gray or color, annotations. |
| [text/](text/README.md) | Characters, and how they are grouped into lines. |
| [table/](table/README.md) | Finds tables by the lines between their cells. |

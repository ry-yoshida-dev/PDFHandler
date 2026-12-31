# pdfium

## Overview

Types for the part of pypdfium2 this package calls. No other folder imports the library.

## Components

| Component | Description |
|---|---|
| [library.py](library.py) | The library itself with types; the only file that imports it. |
| [functions.py](functions.py) | Functions of the C interface. |
| [opening.py](opening.py) | Opens a document and turns error codes into specific errors. |
| [character_access.py](character_access.py) | Properties of single characters. |
| [path_access.py](path_access.py) | Shape of a drawn path. |
| [document.py](document.py) | Interface of a document. |
| [page.py](page.py) | Interface of a page. |
| [text_page.py](text_page.py) | Interface of the text of a page. |
| [page_object.py](page_object.py) | Interface of an object on a page. |
| [bitmap.py](bitmap.py) | Interface of a drawn image. |
| [matrix.py](matrix.py) | Interface of a transformation. |
| [bookmark.py](bookmark.py) | Interface of an outline entry. |
| [destination.py](destination.py) | Interface of the target of an outline entry. |

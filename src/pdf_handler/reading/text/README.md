# text

## Overview

Characters with positions and fonts, and how they are grouped into lines.

## Components

| Component | Description |
|---|---|
| [character.py](character.py) | `TextCharacter`. |
| [line.py](line.py) | `TextLine`, horizontal or vertical. |
| [character_reader.py](character_reader.py) | Reads characters from PDFium, joining surrogate pairs and marking line breaks. |
| [line_builder.py](line_builder.py) | `TextLineBuilder` groups characters and splits lines at wide gaps. |
| [column_order.py](column_order.py) | Undoes the sorting of PDFium that reverses columns of vertical text. |

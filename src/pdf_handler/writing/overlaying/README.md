# overlaying

## Overview

Puts recognized text over scanned pages, unseen but searchable. The text can come from any recognition program.

## Components

| Component | Description |
|---|---|
| [text_layer.py](text_layer.py) | `TextLayer` writes the text of pages into a file. |
| [recognized_page.py](recognized_page.py) | `RecognizedPage`: the lines of one page and the resolution of its image. |
| [recognized_line.py](recognized_line.py) | `RecognizedLine`: text, corners and direction. |
| [placement.py](placement.py) | Stretches and turns text to fill its area. |
| [character_codes.py](character_codes.py) | Codes and widths of the characters, and the map back to Unicode. |
| [invisible_font.py](invisible_font.py) | The font the text is set in, horizontal and vertical. |
| [blank_true_type.py](blank_true_type.py) | The font file, whose only glyph covers no area. |

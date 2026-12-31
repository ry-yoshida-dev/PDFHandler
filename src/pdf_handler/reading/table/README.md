# table

## Overview

Finds tables by the lines between their cells. Tables whose columns are only set apart by blank space are not divided.

## Components

| Component | Description |
|---|---|
| [finder.py](finder.py) | `TableFinder` finds the tables of a page and sorts the text into cells. |
| [table.py](table.py) | `Table`, with its texts as rows of equal length. |
| [cell.py](cell.py) | `TableCell`, which may cover several rows and columns. |
| [rule.py](rule.py) | A horizontal or vertical line. |
| [rule_reader.py](rule_reader.py) | `RuleReader` finds lines among drawn paths, thin filled rectangles included. |
| [cell_area.py](cell_area.py) | Place of a cell in its grid and on the page. |
| [grid.py](grid.py) | `Grid` groups lines that hang together and divides their area into cells. |

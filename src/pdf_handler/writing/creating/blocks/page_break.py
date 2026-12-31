from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PageBreak:
    """The end of a page, so that what follows starts on a new one."""

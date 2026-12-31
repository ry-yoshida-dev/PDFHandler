from .heading import Heading
from .page_break import PageBreak
from .paragraph import Paragraph
from .picture import Picture
from .text_table import TextTable

type Block = Heading | Paragraph | Picture | TextTable | PageBreak

__all__ = [
    "Block",
    "Heading",
    "PageBreak",
    "Paragraph",
    "Picture",
    "TextTable",
]

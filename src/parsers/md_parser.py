from pathlib import Path

from main.models import Document
from parsers.main_parser import BaseParser


class MdParser(BaseParser):
    """
    Parser for MD (.md) documents.
    """

    def parse(self, file_path: Path) -> Document:
        # TODO
        return Document(
            source_path=str(file_path),
            file_format="md",
            title="title",
            content="content",
            date="20/12/2026"
        )
from pathlib import Path

from main.models import Document
from parsers.main_parser import BaseParser


class CsvParser(BaseParser):
    """
    Parser for CSV (.csv) documents.
    """

    def parse(self, file_path: Path) -> Document:
        #TODO
        return Document(
            source_path=str(file_path),
            file_format="csv",
            title="title",
            content="content",
            date="20/12/2026"
        )
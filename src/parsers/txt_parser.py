
from pathlib import Path

from main.models import Document
from exceptions.exceptions import (
    DocumentReadError,
    EmptyDocumentError
)

from .main_parser import BaseParser


class TxtParser(BaseParser):
    """
    Parser for plain text (.txt) documents.
    """

    def parse(self, file_path: Path) -> Document:
        """
        Read a TXT file and return a normalized Document.

        Args:
            file_path: Path to the TXT file.

        Returns:
            A normalized Document instance.

        Raises:
            UnsupportedFormatError: If the file is not a TXT.
            DocumentReadError: If the file cannot be read.
            EmptyDocumentError: If the file has no usable content.
        """

        file_path = Path(file_path)

        try:
            raw_content = file_path.read_text(encoding="utf-8-sig")

        except UnicodeDecodeError as error:
            raise DocumentReadError(
                f"Unable to decode file '{file_path}': invalid UTF-8 encoding."
            ) from error

        except OSError as error:
            raise DocumentReadError(
                f"Unable to read file '{file_path}': {error}"
            ) from error

        content = self._normalize_content(raw_content)

        if not content:
            raise EmptyDocumentError(
                f"Document '{file_path}' is empty."
            )

        date = self.refine_date(content)
        title = self._extract_title(content, date)


        return Document(
            source_path=str(file_path),
            file_format="txt",
            title=title,
            content=content,
            date=date
        )

    @staticmethod
    def _normalize_content(content: str) -> str:
        """
        Normalize line endings and whitespace.
        """

        content = content.replace("\r\n", "\n").replace("\r", "\n")

        lines = [line.rstrip() for line in content.splitlines()]

        return "\n".join(lines).strip()

    @staticmethod
    def _extract_title(content: str, date: str | None) -> str:
        """
        Extract the first non-empty line as document title.
        """

        for line in content.splitlines():
            if line.strip() and (date is None or date not in line):
                return line.split(".")[0]

        return "Untitled"


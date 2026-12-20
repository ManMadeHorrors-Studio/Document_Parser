import re
from pathlib import Path

from main.models import Document
from exceptions.exceptions import (
    UnsupportedFormatError,
    DocumentReadError,
    EmptyDocumentError
)

from .main_parser import BaseParser


class MdParser(BaseParser):
    """
    Parser for Markdown (.md) documents.
    """

    def parse(self, file_path: Path) -> Document:
        """
        Read a Markdown file and return a normalized Document.

        Args:
            file_path: Path to the Markdown file.

        Returns:
            A normalized Document instance.

        Raises:
            UnsupportedFormatError: If the file is not Markdown.
            DocumentReadError: If the file cannot be read.
            EmptyDocumentError: If the file has no usable content.
        """

        file_path = Path(file_path)

        if file_path.suffix.lower() != ".md":
            raise UnsupportedFormatError(
                f"Unsupported file format: {file_path.suffix}"
            )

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
            file_format="md",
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
    def _extract_title(content: str, date: str | None) -> str | None:
        """
        Extract the first H1 heading or the first non-empty line.
        """

        lines = content.splitlines()

        # Skip optional YAML front matter.
        if lines and lines[0].strip() == "---":
            for index, line in enumerate(lines[1:], start=1):
                if line.strip() == "---":
                    lines = lines[index + 1:]
                    break

        first_non_empty = None
        active_fence = None

        for line in lines:

            fence_match = re.match(r"^ {0,3}(`{3,}|~{3,})", line)

            if fence_match:
                marker = fence_match.group(1)

                if active_fence is None:
                    active_fence = marker[0]

                elif marker[0] == active_fence:
                    active_fence = None

                continue

            if active_fence is not None:
                continue

            stripped_line = line.strip()

            if not stripped_line:
                continue

            if first_non_empty is None and (date is None or date not in line):
                first_non_empty = stripped_line

            heading_match = re.match(
                r"^ {0,3}#(?!#)\s+(.+?)\s*#*\s*$",
                line
            )

            if heading_match:
                return heading_match.group(1).strip()

        return first_non_empty
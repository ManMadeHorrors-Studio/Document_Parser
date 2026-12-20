import csv
from pathlib import Path

from main.models import Document
from exceptions.exceptions import (
    UnsupportedFormatError,
    DocumentReadError,
    EmptyDocumentError,
    DocumentParsingError
)

from .main_parser import BaseParser


class CsvParser(BaseParser):
    """
    Parser for CSV documents.
    """

    def parse(self, file_path: Path) -> Document:
        """
        Read a CSV file and return a normalized Document.

        Args:
            file_path: Path to the CSV file.

        Returns:
            A normalized Document instance.

        Raises:
            UnsupportedFormatError: If the file is not a CSV.
            DocumentReadError: If the file cannot be read.
            EmptyDocumentError: If the file is empty.
            DocumentParsingError: If the CSV structure is invalid.
        """

        file_path = Path(file_path)

        if file_path.suffix.lower() != ".csv":
            raise UnsupportedFormatError(
                f"Unsupported file format: {file_path.suffix}"
            )

        try:
            with file_path.open(
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:

                sample = csv_file.read(8192)
                csv_file.seek(0)

                try:
                    dialect = csv.Sniffer().sniff(
                        sample,
                        delimiters=",;\t|"
                    )
                except csv.Error:
                    dialect = csv.excel

                reader = csv.reader(
                    csv_file,
                    dialect=dialect,
                    strict=True
                )

                rows = list(reader)

        except UnicodeDecodeError as error:
            raise DocumentReadError(
                f"Unable to decode file '{file_path}': invalid UTF-8 encoding."
            ) from error

        except csv.Error as error:
            raise DocumentParsingError(
                f"Unable to parse CSV file '{file_path}': {error}"
            ) from error

        except OSError as error:
            raise DocumentReadError(
                f"Unable to read file '{file_path}': {error}"
            ) from error

        rows = [
            [value.strip() for value in row]
            for row in rows
            if any(value.strip() for value in row)
        ]

        if not rows:
            raise EmptyDocumentError(
                f"Document '{file_path}' is empty."
            )

        headers = rows[0]
        data_rows = rows[1:]

        if any(not header for header in headers):
            raise DocumentParsingError(
                f"CSV file '{file_path}' contains empty column names."
            )

        normalized_headers = [
            header.casefold() for header in headers
        ]

        if len(set(normalized_headers)) != len(headers):
            raise DocumentParsingError(
                f"CSV file '{file_path}' contains duplicate column names."
            )

        for row_number, row in enumerate(data_rows, start=2):

            if len(row) != len(headers):
                raise DocumentParsingError(
                    f"Invalid row {row_number} in '{file_path}': "
                    f"expected {len(headers)} columns, got {len(row)}."
                )

        title_index = self._find_column(
            headers,
            {"title", "titolo", "document_title"}
        )

        date_index = self._find_column(
            headers,
            {"date", "data", "document_date"}
        )

        title = self._extract_first_value(data_rows, title_index)

        date_row = self._extract_first_value(data_rows, date_index)

        date =  self.refine_date(date_row)

        if not title:
            title = file_path.stem

        content = self._normalize_content(headers, data_rows)

        return Document(
            source_path=str(file_path),
            file_format="csv",
            title=title,
            content=content,
            date=date
        )

    @staticmethod
    def _find_column(
        headers: list[str],
        column_names: set[str]
    ) -> int | None:
        """
        Find the index of a column matching one of the given names.
        """

        for index, header in enumerate(headers):
            if header.casefold() in column_names:
                return index

        return None

    @staticmethod
    def _extract_first_value(
        rows: list[list[str]],
        column_index: int | None
    ) -> str | None:
        """
        Extract the first non-empty value from a given column.
        """

        if column_index is None:
            return None

        for row in rows:
            value = row[column_index].strip()

            if value:
                return value

        return None

    @staticmethod
    def _normalize_content(
        headers: list[str],
        rows: list[list[str]]
    ) -> str:
        """
        Convert CSV rows into normalized text.
        """

        if not rows:
            return "Columns: " + " | ".join(headers)

        content_lines = []

        for row in rows:

            fields = [
                f"{header}: {value}"
                for header, value in zip(headers, row)
                if value
            ]

            if fields:
                content_lines.append(" | ".join(fields))

        return "\n".join(content_lines).strip()
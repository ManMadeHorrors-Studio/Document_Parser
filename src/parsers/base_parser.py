from abc import ABC, abstractmethod
import re
from datetime import datetime
from pathlib import Path

from main.models import Document


class BaseParser(ABC):
    """
    Abstract base class for document parsers.
    """

    @abstractmethod
    def parse(self, file_path: Path) -> Document:
        """
        Parse a document and return a normalized Document object.

        Args:
            file_path: Path to the source file.

        Returns:
            A normalized Document instance.
        """
        raise NotImplementedError

    @staticmethod
    def refine_date(text_to_refine: str | None) -> str | None:
        """
        Extract the first valid date from the content.

        Supported formats:
            YYYY-MM-DD
            DD/MM/YYYY
            DD-MM-YYYY
            YYYY/MM/DD
            DD/MM/YY
            DD-MM-YY
            YY/MM/DD
        """

        if text_to_refine is not None:

            date_pattern = (
                r"\b(?:"
                r"\d{4}-\d{2}-\d{2}|"
                r"\d{2}/\d{2}/\d{4}|"
                r"\d{2}-\d{2}-\d{4}|"
                r"\d{4}/\d{2}/\d{2}|"
                r"\d{2}/\d{2}/\d{2}|"
                r"\d{2}-\d{2}-\d{2}"
                r")\b"
            )

            for match in re.finditer(date_pattern, text_to_refine):

                date_candidate = match.group()

                if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_candidate):
                    date_formats = ["%Y-%m-%d"]

                elif re.fullmatch(r"\d{2}/\d{2}/\d{4}", date_candidate):
                    date_formats = ["%d/%m/%Y"]

                elif re.fullmatch(r"\d{2}-\d{2}-\d{4}", date_candidate):
                    date_formats = ["%d-%m-%Y"]

                elif re.fullmatch(r"\d{4}/\d{2}/\d{2}", date_candidate):
                    date_formats = ["%Y/%m/%d"]

                elif re.fullmatch(r"\d{2}/\d{2}/\d{2}", date_candidate):
                    date_formats = ["%d/%m/%y", "%y/%m/%d"]

                elif re.fullmatch(r"\d{2}-\d{2}-\d{2}", date_candidate):
                    date_formats = ["%d-%m-%y"]

                else:
                    continue

                for date_format in date_formats:
                    try:
                        datetime.strptime(date_candidate, date_format)
                        return date_candidate

                    except ValueError:
                        continue

                return None

        return None
import json
from pathlib import Path
import re
from collections import Counter

from .main import parsing_start, PARSED_RESULT, SCHEMA_VERSION, Document, OUTPUT_DATA_SCHEME
from .models import UNTITLED_TITLE

REQUIRED_FIELDS = {
    "index": "index",
    "source_path": "source_path",
    "file_format": "file_format",
    "title": "title",
    "content": "content",
    "date": "date",
    "word_count": "word_count",
    "excerpt": "excerpt"
}

class Knowledge:
    """
    Manage the documents stored in the knowledge base.
    """

    def __init__(
        self,
        input_path: str | Path,
        output_path: str | Path
    ):
        """
        Initialize the knowledge base paths.
        """

        self.input_path = Path(input_path)
        self.output_path = Path(output_path)

        self.json_path = self.output_path / PARSED_RESULT

    def list_documents(self) -> list[Document]:
        """
        Return all documents stored in the knowledge base.
        """

        return self._load_documents()

    def _load_documents(self) -> list[Document]:
        """
        Load documents from JSON.

        If the JSON file is missing or invalid,
        rebuild the knowledge base by parsing the input directory.
        """

        try:
            return self._read_documents_json()

        except (OSError, UnicodeError, ValueError, TypeError, KeyError) as error:

            print(
                f"Knowledge base unavailable or invalid: {error}"
            )

            print("Rebuilding knowledge base...")

            parsing_start(
                input_path=self.input_path,
                output_path=self.output_path
            )

            return self._read_documents_json()

    def _read_documents_json(self) -> list[Document]:
        """
        Read and validate the JSON file.

        Returns:
            A list of reconstructed Document objects.

        Raises:
            ValueError: If the JSON structure is invalid.
        """

        with self.json_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Invalid JSON root structure.")

        if data.get(OUTPUT_DATA_SCHEME["schema_version"]) != SCHEMA_VERSION:
            raise ValueError("Unsupported JSON schema version.")

        if not isinstance(data.get(OUTPUT_DATA_SCHEME["summary"]), dict):
            raise ValueError("Missing or invalid summary.")

        if not isinstance(data.get(OUTPUT_DATA_SCHEME["documents"]), list):
            raise ValueError("Missing or invalid documents list.")

        if not isinstance(data.get(OUTPUT_DATA_SCHEME["errors"]), list):
            raise ValueError("Missing or invalid errors list.")

        documents = data[OUTPUT_DATA_SCHEME["documents"]]
        errors = data[OUTPUT_DATA_SCHEME["errors"]]
        summary = data[OUTPUT_DATA_SCHEME["summary"]]

        if summary.get(OUTPUT_DATA_SCHEME["processed"]) != len(documents):
            raise ValueError("Inconsistent processed documents count.")

        if summary.get(OUTPUT_DATA_SCHEME["discarded"]) != len(errors):
            raise ValueError("Inconsistent discarded documents count.")

        if summary.get(OUTPUT_DATA_SCHEME["total_files"]) != len(documents) + len(errors):
            raise ValueError("Inconsistent total files count.")

        return self._deserialize_documents(documents)

    @staticmethod
    def _deserialize_documents(
            documents_data: list[dict]
    ) -> list[Document]:
        """
        Reconstruct Document objects from JSON data.

        Args:
            documents_data: List of serialized documents.

        Returns:
            A list of Document instances.
        """

        documents = []
        used_indexes = set()

        for document_data in documents_data:

            if not isinstance(document_data, dict):
                raise ValueError("Invalid document entry.")

            if not set(REQUIRED_FIELDS.values()).issubset(document_data):
                raise ValueError("Missing document attributes.")

            index = document_data[REQUIRED_FIELDS["index"]]

            if not isinstance(index, str) or not index.isdigit():
                raise ValueError(f"Invalid document index: {index}")

            if index in used_indexes:
                raise ValueError(f"Duplicate document index: {index}")

            used_indexes.add(index)

            if not isinstance(document_data[REQUIRED_FIELDS["source_path"]], str):
                raise ValueError("Invalid source_path.")

            if not isinstance(document_data[REQUIRED_FIELDS["file_format"]], str):
                raise ValueError("Invalid file_format.")

            if not isinstance(document_data[REQUIRED_FIELDS["title"]], str):
                raise ValueError("Invalid title.")

            if not isinstance(document_data["content"], str):
                raise ValueError("Invalid content.")

            if document_data[REQUIRED_FIELDS["date"]] is not None and not isinstance(
                    document_data[REQUIRED_FIELDS["date"]], str
            ):
                raise ValueError("Invalid date.")

            if type(document_data[REQUIRED_FIELDS["word_count"]]) is not int:
                raise ValueError("Invalid word_count.")

            if document_data[REQUIRED_FIELDS["word_count"]] < 0:
                raise ValueError("Invalid word_count.")

            if not isinstance(document_data["excerpt"], str):
                raise ValueError("Invalid excerpt.")

            document = Document(
                index=index,
                source_path=document_data[REQUIRED_FIELDS["source_path"]],
                file_format=document_data[REQUIRED_FIELDS["file_format"]],
                title=document_data[REQUIRED_FIELDS["title"]],
                content=document_data[REQUIRED_FIELDS["content"]],
                date=document_data[REQUIRED_FIELDS["date"]]
            )

            if document.word_count != document_data[REQUIRED_FIELDS["word_count"]]:
                raise ValueError(
                    f"Inconsistent word count for document {index}."
                )

            if document.excerpt != document_data["excerpt"]:
                raise ValueError(
                    f"Inconsistent excerpt for document {index}."
                )

            documents.append(document)

        return documents


    @staticmethod
    def _tokenize(text: str) -> set[str]:
        """
        Extract normalized words from a text.
        """

        return set(re.findall(r"[^\W_]+", text.casefold()))

    def search(
            self,
            keyword: str,
            search_in: str = "all"
    ) -> list[Document]:
        """
        Search documents using one or more keywords.

        All keywords must be present in the selected document fields.

        Args:
            keyword: Text containing the search keywords.
            search_in: Search scope ('title', 'content' or 'all').

        Returns:
            A list of matching Document objects.

        Raises:
            ValueError: If the keyword or search scope is invalid.
        """

        if not isinstance(keyword, str):
            raise TypeError("Keyword must be a string.")

        search_in = search_in.casefold()

        if search_in not in {REQUIRED_FIELDS["title"], REQUIRED_FIELDS["content"], "all"}:
            raise ValueError(
                "search_in must be 'title', 'content' or 'all'."
            )

        search_terms = self._tokenize(keyword)

        if not search_terms:
            raise ValueError("Search keyword cannot be empty.")

        documents = self._load_documents()

        results = []

        for document in documents:

            if document.title != UNTITLED_TITLE:
                title_terms = self._tokenize(document.title)
            else:
                title_terms = []
            content_terms = self._tokenize(document.content)

            if search_in == REQUIRED_FIELDS["title"]:
                available_terms = title_terms

            elif search_in == REQUIRED_FIELDS["content"]:
                available_terms = content_terms

            else:
                available_terms = title_terms | content_terms

            if search_terms.issubset(available_terms):
                results.append(document)

        return results

    def filter_by_format(self, file_format: str) -> list[Document]:
        """
        Return all documents matching the specified format.

        Args:
            file_format: Document format (txt, md, csv).

        Returns:
            A list of matching Document objects.
        """

        if not isinstance(file_format, str):
            raise TypeError("File format must be a string.")

        normalized_format = file_format.strip().casefold().lstrip(".")

        if not normalized_format:
            raise ValueError("File format cannot be empty.")

        documents = self._load_documents()

        return [
            document
            for document in documents
            if document.file_format.casefold() == normalized_format
        ]

    def get_statistics(self) -> dict:
        """
        Calculate summary statistics for the knowledge base.

        Returns:
            A dictionary containing document and archive statistics.
        """

        documents = self._load_documents()

        total_documents = len(documents)

        documents_by_format = dict(
            sorted(
                Counter(
                    document.file_format.casefold()
                    for document in documents
                ).items()
            )
        )

        total_words = sum(
            document.word_count for document in documents
        )

        average_words = (
            round(total_words / total_documents, 2)
            if total_documents > 0
            else 0
        )

        documents_with_date = sum(
            1 for document in documents
            if document.date
        )

        longest_documents = sorted(
            documents,
            key=lambda document: (-document.word_count, int(document.index))
        )[:5]

        shortest_documents = sorted(
            documents,
            key=lambda document: (document.word_count, int(document.index))
        )[:5]

        return {
            "total_documents": total_documents,
            "documents_by_format": documents_by_format,
            "total_words": total_words,
            "average_words_per_document": average_words,
            "documents_with_date": documents_with_date,
            "documents_without_date": total_documents - documents_with_date,
            "longest_documents": [
                document.title
                for document in longest_documents
            ],
            "shortest_documents": [
                document.title
                for document in shortest_documents
            ]
        }
from pathlib import Path
from threading import Thread
from queue import Queue
from dataclasses import asdict
import json

from main.models import Document

from exceptions import (
    KnowledgeBaseError,
    UnsupportedFormatError
)
from parsers.csv_parser import CsvParser
from parsers.md_parser import MdParser
from parsers.txt_parser import TxtParser

PARSED_RESULT = "documents_knowledge.json"
SCHEMA_VERSION = 1

PARSER_REGISTRY = {
    ".txt": TxtParser,
    ".md": MdParser,
    ".csv": CsvParser
}

OUTPUT_DATA_SCHEME = {
    "schema_version": "schema_version",
    "summary": "summary",
    "total_files": "total_files",
    "processed": "processed",
    "discarded": "discarded",
    "documents": "documents",
    "errors": "errors"
}

def _parse_file(
    file_path: Path,
    results_queue: Queue
) -> None:
    """
    Parse a single file and store its result in a shared queue.
    """

    try:
        parser_class = PARSER_REGISTRY.get(file_path.suffix.lower())

        if parser_class is None:
            raise UnsupportedFormatError(
                f"Unsupported file format: {file_path.suffix}"
            )

        parser = parser_class()

        document = parser.parse(file_path)

        results_queue.put((file_path, document, None))

    except KnowledgeBaseError as error:
        results_queue.put((file_path, None, error))

    except Exception as error:
        results_queue.put((file_path, None, error))


def parsing_start(
    input_path: str | Path,
    output_path: str | Path
) -> list[Document]:
    """
    Parse all files in the input directory concurrently.

    Each file is processed by a dedicated thread.
    Successful documents and parsing errors are collected
    and saved as a JSON report.

    Args:
        input_path: Directory containing source documents.
        output_path: Directory where parsing results are saved.

    Returns:
        List of successfully parsed Document objects.
    """

    input_dir = Path(input_path)
    output_dir = Path(output_path)

    if not input_dir.exists():
        raise FileNotFoundError(
            f"Input directory does not exist: {input_dir}"
        )

    if not input_dir.is_dir():
        raise NotADirectoryError(
            f"Input path is not a directory: {input_dir}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(
        file_path
        for file_path in input_dir.iterdir()
        if file_path.is_file()
    )

    results_queue = Queue()

    threads = []

    for file_path in files:

        thread = Thread(
            target=_parse_file,
            args=(file_path, results_queue),
            name=f"parser-{file_path.name}"
        )

        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    documents = []
    errors = []

    for _ in threads:

        file_path, document, error = results_queue.get()

        if error is not None:

            errors.append({
                "file": str(file_path),
                "error_type": type(error).__name__,
                "message": str(error)
            })

        else:
            documents.append(document)

    documents.sort(key=lambda doc: doc.source_path.lower())

    for index, document in enumerate(documents):
        document.index = str(index)

    _save_results(output_dir, documents, errors)

    print("\nParsing summary")
    print("-------------------------")
    print(f"Files found: {len(files)}")
    print(f"Successfully parsed: {len(documents)}")
    print(f"Discarded: {len(errors)}")

    for error in errors:
        print(
            f"[{error['error_type']}] "
            f"{error['file']}: {error['message']}"
        )

    print("-------------------------")
    print(f"Results saved in: {output_dir}")

    return documents

def _save_results(
    output_dir: Path,
    documents: list[Document],
    errors: list[dict]
) -> None:
    """
    Save parsed documents and parsing errors to a JSON file.
    """

    output_data = {
        OUTPUT_DATA_SCHEME["schema_version"]: SCHEMA_VERSION,
        OUTPUT_DATA_SCHEME["summary"]: {
            OUTPUT_DATA_SCHEME["total_files"]: len(documents) + len(errors),
            OUTPUT_DATA_SCHEME["processed"]: len(documents),
            OUTPUT_DATA_SCHEME["discarded"]: len(errors)
        },
        OUTPUT_DATA_SCHEME["documents"]: [
            asdict(document)
            for document in documents
        ],
        OUTPUT_DATA_SCHEME["errors"]: errors
    }

    output_file = output_dir / PARSED_RESULT

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            indent=4,
            ensure_ascii=False
        )

def hello_parser(hello):
    """
    Fun to test the Colab connection.
    """

    print(f"Hello, {hello}!")
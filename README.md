# Document_Parser
Python document parser


NON COMMITTARE PER ORA

comando da lanciare in win per installare le dipendenze: py -m pip install -r requirements.txt


per aggiungere un nuovo parser mettere la sua classe e aggiungerla all'elenco PARSER_REGISTRY


# Document Parser & Knowledge Base

A Python-based document parsing and knowledge base system that processes documents in different formats, extracts and normalizes their content and metadata, and provides search, filtering and statistical analysis capabilities.

## Features

### Document Parsing
- Supports three document formats: TXT, Markdown (`.md`) and CSV.
- Automatically detects the file format and selects the appropriate parser.
- Processes files concurrently using Python threads.
- Extracts common metadata:
  - Document title
  - Document date, when available
  - Word count
  - Text excerpt
  - Normalized content
  - Unique sequential document identifier
- Handles unsupported formats, unreadable files, empty documents and malformed content without interrupting the overall parsing process.
- Produces a summary of successfully processed and discarded files.

### Knowledge Base
- Loads normalized documents from a persistent JSON file.
- Automatically rebuilds the knowledge base if the JSON file is missing or invalid.
- Lists all available documents.
- Searches documents by keyword in their title, content or both.
- Filters documents by file format.
- Provides archive statistics, including:
  - Total number of documents
  - Number of documents per format
  - Total word count
  - Average word count per document
  - Five longest documents
  - Five shortest documents
  - Number of documents with and without a date.

### Persistence
- Stores normalized documents and parsing information in `documents_knowledge.json`.
- Uses JSON serialization to preserve document metadata and content.
- Reconstructs `Document` objects when loading the knowledge base, avoiding unnecessary parsing operations.

## Project Structure

```text
Document_Parser/
│
├── archive/
│   └── sample documents
│
├── src/
│   ├── main/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── knowledge.py
│   │
│   ├── parsers/
│   │   ├── __init__.py
│   │   ├── base_parser.py
│   │   ├── txt_parser.py
│   │   ├── md_parser.py
│   │   ├── csv_parser.py
│   │   └── utils.py
│   │
│   └── exceptions/
│       ├── __init__.py
│       └── exceptions.py
│
├── output/
│   └── documents_knowledge.json
│
├── local_test.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

The `output/` directory and its JSON file are generated during execution.

## Requirements

- Python 3.10 or later.
- pip.
- Git.

The project currently relies on Python's standard library and does not require additional runtime dependencies.

## Installation

Clone the repository:

```bash
git clone https://github.com/ManMadeHorrors-Studio/Document_Parser.git
cd Document_Parser
```

Create a virtual environment:

**Windows:**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the package and its dependencies:

```bash
python -m pip install -r requirements.txt
```

The package is installed in editable mode. Project metadata and dependencies are declared in `pyproject.toml`, while `requirements.txt` references the local package.

## Usage

### 1. Build the Knowledge Base

The parsing process is started by calling `parsing_start()` with the input and output directory paths.

```python
from pathlib import Path

from main.main import parsing_start


input_path = Path("archive")
output_path = Path("output")

documents = parsing_start(
    input_path=input_path,
    output_path=output_path
)
```

The function:
1. Scans the input directory.
2. Creates a dedicated thread for each file.
3. Selects the appropriate parser based on the file extension.
4. Collects successfully parsed documents and parsing errors.
5. Assigns sequential document identifiers.
6. Saves the results to `output/documents_knowledge.json`.

The parsing process terminates after completing the operation.

### 2. Initialize the Knowledge Base

The `Knowledge` class provides methods to retrieve and query the previously processed documents.

```python
from pathlib import Path

from main import Knowledge


knowledge = Knowledge(
    input_path=Path("archive"),
    output_path=Path("output")
)
```

Documents are loaded from the existing JSON file when available and valid.

If the JSON file is missing or invalid, the parsing process is automatically executed to rebuild the knowledge base.

### 3. List Documents

Retrieve all successfully parsed documents:

```python
documents = knowledge.list_documents()

for document in documents:
    print(document.index, document.title)
```

### 4. Search Documents

Search for one or more keywords in document titles, content or both.

```python
results = knowledge.search(
    keyword="Gandalf",
    search_in="all"
)
```

The `search_in` parameter supports:

| Value | Search scope |
|---|---|
| `title` | Document title only |
| `content` | Document content only |
| `all` | Both title and content |

Searches are case-insensitive and ignore punctuation.

When multiple keywords are provided, all keywords must be present in the selected document fields (AND search).

### 5. Filter by Format

Retrieve documents belonging to a specific format:

```python
markdown_documents = knowledge.filter_by_format("md")
```

Supported formats:
- `txt`
- `md`
- `csv`

The format filter is case-insensitive and accepts extensions with or without the leading dot.

### 6. Get Statistics

Retrieve a summary of the indexed archive:

```python
statistics = knowledge.get_statistics()

print(statistics)
```

The returned dictionary contains:
- Total documents.
- Documents grouped by format.
- Total and average word counts.
- Documents with and without dates.
- Five longest documents.
- Five shortest documents.

## Google Colab

The project includes a Google Colab notebook demonstrating package installation, document parsing and interactive knowledge base exploration.

**Colab Notebook:** [Open Document Parser](https://colab.research.google.com/drive/1ZeQF1bF_FbNoKr09ycFn27W_HvBuroH2?usp=sharing)

The notebook clones the GitHub repository, installs the package and provides an interactive interface to execute searches, filters and statistical operations.

## Technical Overview

The project follows an object-oriented architecture with clearly separated responsibilities:

- **Document:** Common data model for normalized documents.
- **BaseParser:** Abstract base class defining the parser interface.
- **TXTParser, MdParser and CsvParser:** Format-specific parsing implementations.
- **Custom Exceptions:** Dedicated exceptions for unsupported formats, reading errors, empty documents and parsing errors.
- **Parsing Module:** Coordinates concurrent document processing and JSON generation.
- **Knowledge:** Handles JSON loading, document retrieval, keyword searches, format filtering and statistics.

The package follows a modular structure designed to make it easier to maintain and extend with additional document formats.

## Extending Supported Formats

The parser architecture is designed to be easily extensible.

Adding support for a new document format does not require modifying the existing parsing logic. It only requires creating a new parser class and registering it in `PARSER_REGISTRY`.

To add a new format:

1. Create a new parser module inside `src/parsers/` (e.g. `pdf_parser.py`).
2. Implement a new parser class inheriting from `BaseParser`.
3. Implement the `parse()` method, returning a normalized `Document` object.
4. Import the new parser class in the module containing `PARSER_REGISTRY`.
5. Add the file extension and its corresponding parser class to the registry.

For example, to add PDF support:

```python
from parsers.pdf_parser import PdfParser

PARSER_REGISTRY = {
    ".txt": TxtParser,
    ".md": MarkdownParser,
    ".csv": CsvParser,
    ".pdf": PdfParser
}
```

The parsing engine automatically selects the appropriate parser based on the file extension.

This design follows the Open/Closed Principle: the system can be extended with new formats without modifying the existing parsing orchestration logic.

If the new parser requires external libraries, their dependencies must also be declared in `pyproject.toml`.
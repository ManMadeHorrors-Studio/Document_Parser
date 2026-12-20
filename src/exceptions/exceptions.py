class KnowledgeBaseError(Exception):
    """Base exception for the knowledge base application."""


class UnsupportedFormatError(KnowledgeBaseError):
    """Raised when a file has an unsupported format."""


class DocumentReadError(KnowledgeBaseError):
    """Raised when a document cannot be read."""


class EmptyDocumentError(KnowledgeBaseError):
    """Raised when a document contains no usable content."""


class DocumentParsingError(KnowledgeBaseError):
    """Raised when a document cannot be parsed correctly."""
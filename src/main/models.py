from dataclasses import dataclass, field

UNTITLED_TITLE = "Untitled"

@dataclass
class Document:
    """
    Represent a document with normalized content and metadata.
    """

    index: str | None
    source_path: str
    file_format: str
    title: str | None
    content: str
    date: str | None = None

    word_count: int = field(init=False)
    excerpt: str = field(init=False)


    def __post_init__(self):
        """
        Calculate derived attributes after object initialization.
        """

        self.word_count = len(self.content.split())

        self.excerpt = self.truncate_text()

        if self.title is None:
            self.title = UNTITLED_TITLE


    def truncate_text(self, limite: int = 200, max_extra: int = 20) -> str:
        """
        Generate the excerpt.
        """

        testo = self.content[:limite]

        if len(testo) <= limite:
            testo_result = testo

        # If the boundary is already on whitespace, no word is cut mid-way.
        elif testo[limite].isspace() or (limite > 0 and testo[limite - 1].isspace()):
            testo_result = testo[:limite].rstrip()
        else:
            max_end = min(len(testo), limite + max_extra)
            next_space = testo.find(" ", limite, max_end)

            if next_space != -1:
                testo_result = testo[:next_space].rstrip()
            else:
            # Last word longer than max_extra
                testo_result = testo[:max_end].rstrip()

        return testo_result
"""Splits a knowledge base document into small pieces for search."""

from dataclasses import dataclass

import yaml

# The embedding model ignores text after 256 tokens, so chunks must stay below that.
MAX_WORDS = 110


@dataclass(frozen=True)
class Chunk:
    document_id: str
    position: int
    title: str
    category: str
    severity: str
    tags: str
    section: str
    content: str

    @property
    def embedding_text(self) -> str:
        """Text given to the embedding model. The title tells it what the steps are about."""
        return f"{self.title}\n{self.section}\n{self.content}"


def chunk_document(markdown: str) -> list[Chunk]:
    """Split a document by section, and split long sections between list items."""
    _, front_matter, body = markdown.split("---\n", 2)
    metadata = yaml.safe_load(front_matter)

    pieces = []
    for block in body.split("\n## ")[1:]:
        section, _, text = block.partition("\n")
        pieces += [(section.strip(), content) for content in split_lines(text)]

    return [
        Chunk(
            document_id=metadata["id"],
            position=position,
            title=metadata["title"],
            category=metadata["category"],
            severity=metadata["severity"],
            tags=", ".join(str(tag) for tag in metadata["tags"]),
            section=section,
            content=content,
        )
        for position, (section, content) in enumerate(pieces)
    ]


def split_lines(text: str) -> list[str]:
    """Group lines into parts of at most MAX_WORDS, without cutting a line in half."""
    parts: list[list[str]] = []
    words = 0
    for line in filter(None, map(str.strip, text.splitlines())):
        count = len(line.split())
        if not parts or words + count > MAX_WORDS:
            parts.append([])
            words = 0
        parts[-1].append(line)
        words += count
    return ["\n".join(part) for part in parts]

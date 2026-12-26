"""Knowledge base documents, for people who want to read what the AI cited."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DocumentChunk
from app.schemas.documents import DocumentSection, DocumentView


def find(session: Session, document_id: str) -> DocumentView | None:
    """Put a document back together from its chunks."""
    chunks = session.scalars(
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.position)
    ).all()
    if not chunks:
        return None

    sections: dict[str, list[str]] = {}
    for chunk in chunks:
        sections.setdefault(chunk.section, []).append(chunk.content)
    return DocumentView(
        id=document_id,
        title=chunks[0].title,
        category=chunks[0].category,
        sections=[
            DocumentSection(heading=heading, content="\n".join(parts))
            for heading, parts in sections.items()
        ],
    )

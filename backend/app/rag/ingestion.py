"""Loads the knowledge base into Postgres. Run from backend/: python -m app.rag.ingestion"""

from dataclasses import asdict
from pathlib import Path

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.config import REPO_ROOT
from app.database.session import engine
from app.models import DocumentChunk
from app.rag.chunking import chunk_document
from app.rag.embeddings import embed

KNOWLEDGE_BASE = REPO_ROOT / "knowledge_base"


def ingest(session: Session, folder: Path = KNOWLEDGE_BASE) -> int:
    """Replace all stored chunks with the current documents and return the chunk count.

    The caller commits, so a failure leaves the old chunks in place.
    """
    paths = sorted(folder.glob("*/*.md"))
    if not paths:
        raise FileNotFoundError(f"No documents found in {folder}")

    chunks = [chunk for path in paths for chunk in chunk_document(path.read_text("utf-8"))]
    embeddings = embed([chunk.embedding_text for chunk in chunks])

    session.execute(delete(DocumentChunk))
    session.add_all(
        DocumentChunk(**asdict(chunk), embedding=embedding)
        for chunk, embedding in zip(chunks, embeddings, strict=True)
    )
    session.flush()
    return len(chunks)


if __name__ == "__main__":
    with Session(engine) as session:
        count = ingest(session)
        session.commit()
    print(f"Stored {count} chunks")

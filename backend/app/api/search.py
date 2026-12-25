"""Search endpoint, for trying out retrieval before the agents use it."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.rag import retriever
from app.schemas.search import SearchHit, SearchRequest

router = APIRouter(tags=["search"])


@router.post("/search")
def search(
    request: SearchRequest, session: Annotated[Session, Depends(get_session)]
) -> list[SearchHit]:
    """Return the knowledge base chunks that best match the query."""
    results = retriever.search(session, request.query, request.category, request.limit)
    return [
        SearchHit(
            document_id=result.chunk.document_id,
            title=result.chunk.title,
            category=result.chunk.category,
            severity=result.chunk.severity,
            section=result.chunk.section,
            content=result.chunk.content,
            score=result.score,
            similarity=result.similarity,
        )
        for result in results
    ]

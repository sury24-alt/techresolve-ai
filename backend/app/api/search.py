"""Search endpoint, for trying out retrieval before the agents use it."""

from fastapi import APIRouter

from app.api.dependencies import CurrentUser, SessionDep
from app.rag import retriever
from app.schemas.search import SearchHit, SearchRequest

router = APIRouter(tags=["search"])


@router.post("/search")
def search(request: SearchRequest, user: CurrentUser, session: SessionDep) -> list[SearchHit]:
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

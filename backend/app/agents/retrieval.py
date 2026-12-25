"""Retrieval: collects the documents that the answer must be based on."""

from langgraph.runtime import Runtime
from sqlalchemy import select

from app.models import DocumentChunk
from app.rag import retriever
from app.workflows.state import Context, Evidence, State

# Below this cosine similarity, even the best match is about something else. The value is low on
# purpose: some questions with a good answer score only 0.26, and so do some without one. The
# diagnostic step handles that grey area.
MIN_SIMILARITY = 0.2
MAX_QUERY_LENGTH = 500


def retrieval(state: State, runtime: Runtime[Context]) -> State:
    session = runtime.context.session
    query = state["triage"].search_query.replace("\x00", "")[:MAX_QUERY_LENGTH]
    results = retriever.search(session, query)
    if not results or max(result.similarity for result in results) < MIN_SIMILARITY:
        return {"evidence": [], "problem": "The knowledge base has no document about this."}

    # Small chunks are good for finding a document, but the answer needs all of it. Otherwise a
    # safety step or the escalation rule could be missing. dict.fromkeys keeps the rank order.
    document_ids = list(dict.fromkeys(result.chunk.document_id for result in results))
    chunks = session.scalars(
        select(DocumentChunk)
        .where(DocumentChunk.document_id.in_(document_ids))
        .order_by(DocumentChunk.position)
    )
    ranked = sorted(chunks, key=lambda chunk: document_ids.index(chunk.document_id))
    return {
        "evidence": [
            Evidence(chunk.document_id, chunk.title, chunk.section, chunk.content)
            for chunk in ranked
        ]
    }

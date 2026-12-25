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

    chunks = [result.chunk for result in results]
    # Search may return only the steps of a document. Always add its escalation rule, so the
    # next step knows when a human must take over.
    rules = session.scalars(
        select(DocumentChunk)
        .where(DocumentChunk.document_id.in_({chunk.document_id for chunk in chunks}))
        .where(DocumentChunk.section == "Escalation rule")
        .order_by(DocumentChunk.id)
    )
    unique = {chunk.id: chunk for chunk in [*chunks, *rules]}
    return {
        "evidence": [
            Evidence(chunk.document_id, chunk.title, chunk.section, chunk.content)
            for chunk in unique.values()
        ]
    }

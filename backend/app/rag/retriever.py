"""Hybrid search: combines search by meaning with search by keyword."""

from dataclasses import dataclass

from sqlalchemy import Text, cast, func, select
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.orm import Session

from app.models import DocumentChunk
from app.rag.embeddings import embed

# How many results each search contributes before the two lists are combined.
CANDIDATES = 20
# Standard constant for reciprocal rank fusion. It stops rank 1 from dominating.
RRF_K = 60


@dataclass(frozen=True)
class SearchResult:
    chunk: DocumentChunk
    # Combined rank score. Only useful for ordering results of the same query.
    score: float
    # Cosine similarity to the query, at most 1. Shows how strong the evidence is.
    similarity: float


def search(
    session: Session, query: str, category: str | None = None, limit: int = 5
) -> list[SearchResult]:
    distance = DocumentChunk.embedding.cosine_distance(embed([query])[0])
    # plainto_tsquery needs every word to match, which is too strict for a full sentence.
    # Replacing AND with OR lets one exact match, such as an error code, count.
    all_words = func.plainto_tsquery("english", query)
    any_word = cast(func.replace(cast(all_words, Text), "&", "|"), TSQUERY)
    keyword_rank = func.ts_rank(DocumentChunk.search_vector, any_word)

    base = select(DocumentChunk, (1 - distance).label("similarity"))
    if category:
        base = base.where(DocumentChunk.category == category)

    semantic = base.order_by(distance, DocumentChunk.id).limit(CANDIDATES)
    keyword = (
        base.where(DocumentChunk.search_vector.op("@@")(any_word))
        .order_by(keyword_rank.desc(), DocumentChunk.id)
        .limit(CANDIDATES)
    )

    scores: dict[int, float] = {}
    found: dict[int, tuple[DocumentChunk, float]] = {}
    for statement in (semantic, keyword):
        for rank, (chunk, similarity) in enumerate(session.execute(statement), start=1):
            scores[chunk.id] = scores.get(chunk.id, 0) + 1 / (RRF_K + rank)
            found[chunk.id] = (chunk, similarity)

    best = sorted(scores, key=scores.__getitem__, reverse=True)[:limit]
    return [SearchResult(found[id_][0], scores[id_], found[id_][1]) for id_ in best]

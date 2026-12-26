"""Hybrid search: combines search by meaning with search by keyword, then reranks."""

from dataclasses import dataclass, replace

from sqlalchemy import Select, Text, cast, func, select
from sqlalchemy.dialects.postgresql import TSQUERY
from sqlalchemy.orm import Session

from app.models import DocumentChunk
from app.rag.embeddings import embed
from app.rag.reranker import relevance

# How many results each search contributes.
CANDIDATES = 20
# How many of the combined results are reranked. This is the slowest step, so keep it small.
RERANKED = 10
# Standard constant for reciprocal rank fusion. It stops rank 1 from dominating.
RRF_K = 60


@dataclass(frozen=True)
class SearchResult:
    chunk: DocumentChunk
    # Cosine similarity to the query, at most 1. Shows how strong the evidence is.
    similarity: float
    # Score from the last step that ordered the results. Only comparable within one query.
    score: float = 0


def search(
    session: Session, query: str, category: str | None = None, limit: int = 5
) -> list[SearchResult]:
    semantic, keyword = find_candidates(session, query, category)
    return rerank(query, fuse(semantic, keyword)[:RERANKED])[:limit]


def find_candidates(
    session: Session, query: str, category: str | None = None
) -> tuple[list[SearchResult], list[SearchResult]]:
    """Return the best semantic matches and the best keyword matches, each in rank order."""
    distance = DocumentChunk.embedding.cosine_distance(embed([query])[0])
    # plainto_tsquery needs every word to match, which is too strict for a full sentence.
    # Replacing AND with OR lets one exact match, such as an error code, count.
    all_words = func.plainto_tsquery("english", query)
    any_word = cast(func.replace(cast(all_words, Text), "&", "|"), TSQUERY)
    keyword_rank = func.ts_rank(DocumentChunk.search_vector, any_word)

    base = select(DocumentChunk, 1 - distance).limit(CANDIDATES)
    if category:
        base = base.where(DocumentChunk.category == category)

    def run(statement: Select) -> list[SearchResult]:
        return [SearchResult(chunk, similarity) for chunk, similarity in session.execute(statement)]

    semantic = run(base.order_by(distance, DocumentChunk.id))
    keyword = run(
        base.where(DocumentChunk.search_vector.op("@@")(any_word)).order_by(
            keyword_rank.desc(), DocumentChunk.id
        )
    )
    return semantic, keyword


def fuse(*rankings: list[SearchResult]) -> list[SearchResult]:
    """Merge ranked lists. A chunk that ranks well in several lists comes first."""
    scores: dict[int, float] = {}
    results: dict[int, SearchResult] = {}
    for ranking in rankings:
        for rank, result in enumerate(ranking, start=1):
            key = result.chunk.id
            scores[key] = scores.get(key, 0) + 1 / (RRF_K + rank)
            results[key] = result
    return sort_by_score([replace(results[key], score=scores[key]) for key in scores])


def rerank(query: str, results: list[SearchResult]) -> list[SearchResult]:
    """Reorder results with the reranking model."""
    if not results:
        return []
    scores = relevance(query, [f"{r.chunk.title}\n{r.chunk.content}" for r in results])
    return sort_by_score(
        [replace(result, score=score) for result, score in zip(results, scores, strict=True)]
    )


def sort_by_score(results: list[SearchResult]) -> list[SearchResult]:
    return sorted(results, key=lambda result: result.score, reverse=True)

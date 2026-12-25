from app.models import DocumentChunk
from app.rag import retriever
from app.rag.retriever import SearchResult, fuse, rerank


def result(id_: int) -> SearchResult:
    return SearchResult(DocumentChunk(id=id_, title="t", content=str(id_)), similarity=0.5)


def ids(results: list[SearchResult]) -> list[int]:
    return [item.chunk.id for item in results]


def test_fuse_prefers_chunks_found_by_both_searches():
    fused = fuse([result(1), result(2)], [result(2), result(3)])

    assert ids(fused) == [2, 1, 3]


def test_rerank_orders_by_model_score(monkeypatch):
    monkeypatch.setattr(
        retriever, "relevance", lambda query, texts: [float(text[-1]) for text in texts]
    )

    assert ids(rerank("query", [result(1), result(3), result(2)])) == [3, 2, 1]
    assert rerank("query", []) == []

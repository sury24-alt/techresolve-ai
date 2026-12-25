"""Scores search results again with a slower, more accurate model."""

from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING

from app.config import settings

if TYPE_CHECKING:
    from sentence_transformers import CrossEncoder


@lru_cache(maxsize=1)
def get_model() -> CrossEncoder:
    """Load the model once. The first call downloads about 90 MB."""
    from sentence_transformers import CrossEncoder

    return CrossEncoder(settings.reranker_model)


def relevance(query: str, texts: list[str]) -> list[float]:
    """Score how well each text answers the query. Higher is better.

    The embedding model reads the query and the text separately. This model reads them
    together, which is more accurate but too slow to run on every chunk.
    """
    return get_model().predict([(query, text) for text in texts]).tolist()

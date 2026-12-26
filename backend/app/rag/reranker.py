"""Scores search results again with a slower, more accurate model."""

from functools import lru_cache

import numpy as np

from app.config import settings
from app.rag.onnx_model import OnnxModel

MAX_TOKENS = 512


@lru_cache(maxsize=1)
def get_model() -> OnnxModel:
    return OnnxModel(settings.reranker_model, MAX_TOKENS)


def relevance(query: str, texts: list[str]) -> list[float]:
    """Score how well each text answers the query. Higher is better.

    The embedding model reads the query and the text separately. This model reads them
    together, which is more accurate but too slow to run on every chunk.
    """
    results = get_model().run([(query, text) for text in texts])
    return np.concatenate([scores[:, 0] for scores, _ in results]).tolist()

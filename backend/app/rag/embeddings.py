"""Turns text into vectors, so that texts with a similar meaning end up close together."""

from functools import lru_cache

import numpy as np

from app.config import settings
from app.rag.onnx_model import OnnxModel

# The model was trained on short texts and ignores anything after this.
MAX_TOKENS = 256


@lru_cache(maxsize=1)
def get_model() -> OnnxModel:
    return OnnxModel(settings.embedding_model, MAX_TOKENS)


def embed(texts: list[str]) -> list[list[float]]:
    vectors = []
    for token_vectors, mask in get_model().run(texts):
        # The vector of a text is the average of its token vectors, without the padding.
        weights = mask[:, :, None]
        average = (token_vectors * weights).sum(axis=1) / weights.sum(axis=1)
        vectors.append(average / np.linalg.norm(average, axis=1, keepdims=True))
    return np.concatenate(vectors).tolist()

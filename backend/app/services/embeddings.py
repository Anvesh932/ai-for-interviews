"""Embedding functions — the one place that talks to the embedding model.

`embed_texts` is the injected `embed_fn` used by both ingestion and scoring, so
tests can stub a single seam (see tests/fakes.py).
"""

from app.core.ai import get_openai_client
from app.core.config import get_settings


def embed_texts(texts: list[str]) -> list[list[float]]:
    settings = get_settings()
    client = get_openai_client("embeddings")
    response = client.embeddings.create(model=settings.embedding_model, input=texts)
    return [item.embedding for item in response.data]

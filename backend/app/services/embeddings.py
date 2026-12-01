"""Embedding functions — the one place that produces vectors.

Provider-aware (openspec change use-free-ai-providers):

- "local" (default): sentence-transformers, keyless and offline. MiniLM runs
  comfortably on CPU for resume-scale text.
- "openai": text-embedding-3-small via the OpenAI key — the production-shaped
  path for comparison runs.

`embed_texts` is the injected `embed_fn` used by both ingestion and scoring, so
tests stub a single seam (see tests/fakes.py).
"""

from app.core.ai import MissingAIKeyError
from app.core.config import get_settings

_local_model = None


def _get_local_model():
    """Lazy singleton: the ~80 MB model loads on first use and stays cached."""
    global _local_model
    if _local_model is None:
        from sentence_transformers import SentenceTransformer

        _local_model = SentenceTransformer(get_settings().embeddings_model)
    return _local_model


def _embed_local(texts: list[str]) -> list[list[float]]:
    vectors = _get_local_model().encode(texts, normalize_embeddings=True)
    return [v.tolist() for v in vectors]


def _embed_openai(texts: list[str]) -> list[list[float]]:
    settings = get_settings()
    if not settings.llm_api_key:
        raise MissingAIKeyError("LLM_API_KEY", "embeddings")
    from openai import OpenAI

    client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
    response = client.embeddings.create(model=settings.embedding_model, input=texts)
    return [item.embedding for item in response.data]


def embed_texts(texts: list[str]) -> list[list[float]]:
    settings = get_settings()
    if settings.embeddings_provider == "openai":
        return _embed_openai(texts)
    return _embed_local(texts)

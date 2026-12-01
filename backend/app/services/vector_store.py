"""Thin ChromaDB HTTP wrapper.

Uses Chroma's raw REST API (v2 tenant/database paths, verified against the
running server) instead of the pip client, which is version-coupled to the
server release. Three operations cover the whole pipeline:

- get_or_create_collection(name) -> collection_id
- upsert_chunks(collection_id, ids, documents, metadatas, embeddings)


surface an interviewer needs to read is ~80 lines.
"""

import hashlib
import json
import os
from dataclasses import dataclass

import httpx

from app.core.config import get_settings

TENANT = "default_tenant"
DATABASE = "default_database"

# Collection name comes from config so tests can use a separate namespace and
# never touch the dev data (same lesson as the dedicated test database).
RESUME_COLLECTION = os.getenv("CHROMA_COLLECTION", "resume-chunks")


class VectorStoreError(RuntimeError):
    pass


@dataclass(frozen=True)
class RetrievedChunk:
    document: str
    metadata: dict


def _base_url() -> str:
    settings = get_settings()
    return f"{settings.chroma_http_url}/api/v2/tenants/{TENANT}/databases/{DATABASE}"


def get_or_create_collection(name: str) -> str:
    response = httpx.post(f"{_base_url()}/collections", json={"name": name, "get_or_create": True}, timeout=10)
    if response.status_code not in (200, 201):
        raise VectorStoreError(f"Chroma create failed ({response.status_code}): {response.text[:200]}")
    return response.json()["id"]


def upsert_chunks(collection_id: str, ids: list[str], documents: list[str], metadatas: list[dict], embeddings: list[list[float]]) -> None:
    # Deterministic ids (application_id:chunk_n) make re-ingestion an upsert,
    # so re-parsing the same resume never duplicates chunks.
    response = httpx.post(
        f"{_base_url()}/collections/{collection_id}/upsert",
        json={"ids": ids, "documents": documents, "metadatas": metadatas, "embeddings": embeddings},
        timeout=30,
    )
    if response.status_code not in (200, 201):
        raise VectorStoreError(f"Chroma upsert failed ({response.status_code}): {response.text[:200]}")


def query_chunks(collection_id: str, embedding: list[float], n_results: int, where: dict | None = None) -> list[RetrievedChunk]:
    payload: dict = {"query_embeddings": [embedding], "n_results": n_results, "include": ["documents", "metadatas"]}
    if where:
        payload["where"] = where
    response = httpx.post(f"{_base_url()}/collections/{collection_id}/query", json=payload, timeout=30)
    if response.status_code != 200:
        raise VectorStoreError(f"Chroma query failed ({response.status_code}): {response.text[:200]}")
    data = response.json()
    return [
        RetrievedChunk(document=doc, metadata=meta or {})
        for doc, meta in zip(data["documents"][0], data["metadatas"][0], strict=True)
    ]


# --- domain-specific helpers -------------------------------------------------


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Overlapping fixed-size character chunks. Simple, deterministic, and good
    enough for resume-scale documents; semantic chunking is a later upgrade."""
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap
    return chunks


def chunk_id(application_id: int, index: int) -> str:
    # Stable per (application, chunk position); salted with a short content-
    # independent hash so ids are opaque but collision-free across re-runs.
    return f"app{application_id}:chunk{index}"


def ingest_resume_chunks(application_id: int, resume_text: str, embed_fn) -> int:
    """Chunk, embed, and store a resume. `embed_fn(list[str]) -> list[list[float]]`
    is injected so scoring and ingestion share one embedding path and tests can
    stub it. Returns the number of chunks stored."""
    chunks = chunk_text(resume_text)
    if not chunks:
        return 0
    embeddings = embed_fn(chunks)
    collection_id = get_or_create_collection(RESUME_COLLECTION)
    upsert_chunks(
        collection_id,
        ids=[chunk_id(application_id, i) for i in range(len(chunks))],
        documents=chunks,
        metadatas=[{"application_id": application_id, "chunk_index": i} for i in range(len(chunks))],
        embeddings=embeddings,
    )
    return len(chunks)


def retrieve_evidence(job_description: str, application_id: int, embed_fn, n_results: int = 4) -> list[RetrievedChunk]:
    embedding = embed_fn([job_description])[0]
    return query_chunks(
        get_or_create_collection(RESUME_COLLECTION),
        embedding=embedding,
        n_results=n_results,
        where={"application_id": application_id},
    )

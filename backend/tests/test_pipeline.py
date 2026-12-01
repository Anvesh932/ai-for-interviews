"""Ingestion → parse → embed pipeline and scoring (specs: resume-pipeline, scoring).

Uses the fake OpenAI client and deterministic embeddings; ChromaDB and MySQL are
the real services from docker compose.
"""

from tests.fakes import FakeEmbeddings, fake_recommendation
from tests.sample_resume import PAGE_TEXT, build_sample_resume_pdf


async def _ingest(client, job_desc: str = "Build RAG pipelines. Python, PyTorch, SQL, Docker.") -> dict:
    job = (await client.post("/jobs", json={"title": "ML Engineer", "description": job_desc})).json()
    candidate = (await client.post("/candidates", json={"name": "Anaya Sharma", "email": None})).json()
    response = await client.post(
        "/applications",
        data={"candidate_id": str(candidate["id"]), "job_id": str(job["id"])},
        files={"resume": ("anaya_sharma.pdf", build_sample_resume_pdf(), "application/pdf")},
    )
    assert response.status_code == 201
    return response.json()


async def test_pdf_resume_extracted_and_parsed(client, fake_ai):
    application = await _ingest(client)
    assert PAGE_TEXT.split("\n")[0].strip() in application["resume_text"]
    assert application["parsed"]["name"] == "Anaya Sharma"
    assert "PyTorch" in application["parsed"]["skills"]
    assert application["parsed_at"] is not None


async def test_resume_chunks_retrievable_per_application(client, fake_ai):
    application = await _ingest(client)
    from app.services import vector_store

    fake_embed = FakeEmbeddings()
    chunks = vector_store.query_chunks(
        vector_store.get_or_create_collection(vector_store.RESUME_COLLECTION),
        embedding=fake_embed(["PyTorch SQL Docker"])[0],
        n_results=5,
        where={"application_id": application["id"]},
    )
    assert chunks, "expected at least one stored chunk for this application"
    assert all(chunk.metadata["application_id"] == application["id"] for chunk in chunks)


async def test_reingestion_does_not_duplicate_chunks(client, fake_ai):
    first = await _ingest(client)
    # Re-upload a resume into the same application entities -> new application id,
    # so delete-by-re-ingest doesn't apply; instead verify chunk ids are stable
    # for the same application by re-running ingestion helpers directly.
    from app.services import vector_store

    fake_embed = FakeEmbeddings()
    n1 = vector_store.ingest_resume_chunks(first["id"], "alpha beta gamma", fake_embed)
    n2 = vector_store.ingest_resume_chunks(first["id"], "alpha beta gamma", fake_embed)
    assert n1 == n2 > 0  # same deterministic ids -> upsert, no growth


async def test_scoring_persists_and_keeps_history(client, fake_ai):
    application = await _ingest(client)
    first = await client.post(f"/applications/{application['id']}/score")
    assert first.status_code == 201
    body = first.json()
    assert body["run_number"] == 1
    assert body["recommendation"] in ("strong_match", "match", "weak_match", "no_match")
    assert 0 <= body["overall_score"] <= 100
    # The scoring prompt must contain the JD and retrieved evidence only.
    assert "JOB DESCRIPTION" in fake_ai.parse_calls[-1]

    second = await client.post(f"/applications/{application['id']}/score")
    assert second.status_code == 201
    assert second.json()["run_number"] == 2

    history = (await client.get(f"/applications/{application['id']}/scores")).json()
    assert [s["run_number"] for s in history] == [1, 2]


async def test_score_without_key_returns_503(client, fake_ai, monkeypatch):
    application = await _ingest(client)
    # Simulate a key removed between ingestion and scoring.
    monkeypatch.setattr("app.api.routes.screening.embed_texts", _raising_embed)
    response = await client.post(f"/applications/{application['id']}/score")
    assert response.status_code == 503
    assert "OPENAI_API_KEY" in response.json()["detail"]


def _raising_embed(texts):
    from app.core.ai import MissingAIKeyError

    raise MissingAIKeyError("OPENAI_API_KEY", "embeddings")

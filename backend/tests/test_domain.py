"""Domain endpoints: jobs, candidates, applications (spec: screening/domain)."""

from tests.sample_resume import build_sample_resume_pdf


async def test_health_and_ready(client):
    (await client.get("/health")).raise_for_status()
    health = (await client.get("/health")).json()
    assert health["status"] == "ok"

    ready = (await client.get("/ready")).json()
    assert ready["status"] == "ready"
    assert ready["checks"] == {"mysql": "up", "chroma": "up"}


async def test_create_and_list_job(client):
    created = (
        await client.post("/jobs", json={"title": "ML Engineer", "description": "Python, PyTorch, RAG"})
    ).json()
    assert created["id"] > 0 and created["title"] == "ML Engineer"
    jobs = (await client.get("/jobs")).json()
    assert any(j["id"] == created["id"] for j in jobs)


async def test_duplicate_email_rejected(client):
    await client.post("/candidates", json={"name": "A", "email": "a@example.com"})
    response = await client.post("/candidates", json={"name": "B", "email": "a@example.com"})
    assert response.status_code == 409


async def test_application_requires_existing_entities(client):
    response = await client.post("/applications", data={"candidate_id": "999", "job_id": "1"})
    assert response.status_code == 404


async def test_application_without_resume_is_created(client):
    job = (await client.post("/jobs", json={"title": "Backend", "description": "Go, Postgres"})).json()
    candidate = (await client.post("/candidates", json={"name": "No Resume"})).json()
    response = await client.post(
        "/applications", data={"candidate_id": str(candidate["id"]), "job_id": str(job["id"])}
    )
    assert response.status_code == 201
    assert response.json()["resume_text"] is None


async def test_score_without_resume_rejected(client):
    job = (await client.post("/jobs", json={"title": "X", "description": "Y"})).json()
    candidate = (await client.post("/candidates", json={"name": "Z"})).json()
    application = (
        await client.post(
            "/applications", data={"candidate_id": str(candidate["id"]), "job_id": str(job["id"])}
        )
    ).json()
    response = await client.post(f"/applications/{application['id']}/score")
    assert response.status_code == 409


async def test_empty_resume_rejected(client):
    job = (await client.post("/jobs", json={"title": "X", "description": "Y"})).json()
    candidate = (await client.post("/candidates", json={"name": "Z"})).json()
    response = await client.post(
        "/applications",
        data={"candidate_id": str(candidate["id"]), "job_id": str(job["id"])},
        files={"resume": ("empty.pdf", b"", "application/pdf")},
    )
    assert response.status_code == 422


async def test_unreadable_pdf_rejected(client):
    job = (await client.post("/jobs", json={"title": "X", "description": "Y"})).json()
    candidate = (await client.post("/candidates", json={"name": "Z"})).json()
    response = await client.post(
        "/applications",
        data={"candidate_id": str(candidate["id"]), "job_id": str(job["id"])},
        files={"resume": ("bad.pdf", b"%PDF-1.4 garbage", "application/pdf")},
    )
    assert response.status_code == 422

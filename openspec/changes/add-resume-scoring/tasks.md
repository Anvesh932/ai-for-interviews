# Tasks

## 1. Domain model and read/write surface

- [ ] 1.1 Add SQLAlchemy models (Candidate, Job, Application, ResumeScore), Pydantic schemas, and startup table creation; verify tables exist in MySQL after backend start
- [ ] 1.2 Add jobs/candidates/applications CRUD endpoints with duplicate-email and missing-entity handling; verify with curl (create/list, 409 dup email, 404 missing entity)

## 2. AI configuration boundary

- [ ] 2.1 Add `app/core/ai.py`: OpenAI client factory that raises a typed MissingAIKeyError when OPENAI_API_KEY is unset; add exception handler mapping it to HTTP 503 naming the env var; verify health/ready stay green without a key and an AI route returns 503

## 3. Resume pipeline

- [ ] 3.1 Add `services/resume_parser.py` (pypdf extraction, truncation, LLM structured parse) and ingestion inside application creation; verify by uploading a sample PDF resume with a real key
- [ ] 3.2 Add `services/vector_store.py` (httpx Chroma wrapper: get-or-create collection, chunked add with deterministic ids, filtered query) and chunk+embed on ingestion; verify chunks retrievable via filtered query

## 4. Scoring

- [ ] 4.1 Add `services/scoring.py` (retrieve evidence by JD, rubric prompt, schema-validated score, persistence) and `POST /api/applications/{id}/score` with 409/422 guards; verify score stored with history on re-score

## 5. Backend tests

- [ ] 5.1 Add pytest suite: domain endpoints (mock-free), parser/vector/scoring with a fake OpenAI client and in-memory fake vector store; run against a disposable MySQL test database; verify all pass

## 6. Frontend screening page

- [ ] 6.1 Add api client module and Screening page (job form, candidate form, resume upload, score button, results panel); verify `npm run build` and an end-to-end run in the browser with a real key

## 7. Documentation and close-out

- [ ] 7.1 Update docs/architecture.md (data model diagram, pipeline flow) and add docs/resume-bullets.md mapping code → resume bullet 1 → likely interview questions; verify docs match implementation
- [ ] 7.2 Update README quickstart with the new endpoints/pages; commit and push

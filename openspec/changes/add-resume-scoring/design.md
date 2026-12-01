# Design

## Context

The skeleton (bootstrap-project-skeleton) is live: FastAPI + async SQLAlchemy on MySQL,
ChromaDB reachable over HTTP, frontend with a status page. Empty domain tables; no AI
code yet. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- Working ingestion → parse → embed → score pipeline, verifiable with a real resume
- Data model that later pillars (interviews, voice) can extend without migration pain
- AI failures are loud, explicit, and non-crashing (503 naming the missing key)

**Non-Goals:**
- Authentication/roles (separate later change)
- Batch processing, background job queues (synchronous pipeline is fine at this scale)
- PDF layout analysis beyond text extraction (pypdf)

## Decisions

1. **Async SQLAlchemy 2.0 typed models with explicit relationships.** One `models.py`;
   `Application` carries `resume_text` and `parsed_json` (TEXT columns storing JSON) rather
   than a separate resume table — one resume per application is the domain truth, and the
   parsed structure is versioned by `parsed_at`.
2. **LLM calls via structured outputs (OpenAI `responses.parse` with a Pydantic schema).**
   Alternative considered: JSON-mode prompting + manual parsing — brittle. Structured
   outputs give schema-validated results; the schema doubles as documentation.
3. **ChromaDB over its raw HTTP API via a thin httpx wrapper.** Alternative considered:
   `chromadb` pip client — version-coupled to the server (server is 1.0.0; the pip client
   line is moving fast) and drags heavy deps into the backend. The wrapper is ~80 lines,
   fully typed, and interviewers can read every call: create, add, query.
4. **Chunking: ~800 chars with ~120-char overlap.** Large enough to keep context coherent
   for rubric scoring, small enough that retrieval returns focused evidence.
5. **Scoring prompt = JD + retrieved chunks only.** No raw resume text in the prompt — this
   is what makes it RAG: relevance comes from the vector query, and the prompt stays small.
6. **Synchronous request handling** for the pipeline (no queue): uploads are single-resume;
   latency of a few seconds is acceptable and everything stays observable in one request.
7. **Schema creation via `Base.metadata.create_all` on startup.** Alternative considered:
   Alembic migrations — overkill while the model churns; revisit for interviews "how would
   you evolve this schema in production".

## Risks / Trade-offs

- [LLM returns wrong birthday-grade hallucinations] → rubric requires citing retrieved
  chunks; per-criterion scores must average to overall (validated server-side, clamped 0-100)
- [Chroma collection drift vs MySQL] → collection is namespaced `resume-chunks`, metadata
  carries application_id; re-ingestion upserts by deterministic chunk ids `{app_id}:{n}`
- [Large PDFs] → text truncated at 50k chars before LLM parse; chunks capped
- [API key missing] → 503 with the exact env var name; health/ready stay green (deps only)

## Migration Plan

New tables only; created on startup. Rollback = revert commit (no destructive migration).

## Open Questions

None.

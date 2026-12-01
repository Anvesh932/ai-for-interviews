# Resume bullets → code map

This project exists so that every line of the work experience can be walked
through in an interview with working, personally-owned code. Each section maps
one resume bullet to: the code that implements it, the design decisions worth
raising, and the questions an interviewer is likely to ask.

---

## Bullet 1 — Resume parsing and scoring

> "Engineered an end-to-end AI resume scoring and parsing system for an HR AI
> Assistant using LLMs, embeddings, and RAG, automating candidate evaluation
> across job roles."

**Code:**

| Piece | Where |
|---|---|
| PDF/text extraction | `backend/app/services/resume_parser.py` (`extract_text`, pypdf) |
| LLM structured parsing | `parse_resume` + `app/schemas/schemas.py::ParsedResume` (OpenAI structured outputs) |
| Chunking + embeddings | `backend/app/services/vector_store.py` (`chunk_text`, `ingest_resume_chunks`) |
| Vector store | `app/services/vector_store.py` — thin httpx wrapper over ChromaDB's HTTP API |
| Retrieval + rubric scoring | `backend/app/services/scoring.py` + `Recommendation` schema |
| Persistence | `app/models/models.py` — `applications.resume_text/parsed_json`, append-only `resume_scores` |
| API surface | `backend/app/api/routes/screening.py` |
| UI | `frontend/src/Screening.tsx` |

**Design decisions to talk about:**

- Why ChromaDB over FAISS/Qdrant (see `docs/architecture.md` decision table)
- Why the scoring prompt receives **only** JD + retrieved chunks, never the raw resume
- Why scores are append-only (audit trail, model comparison across runs)
- Why AI keys fail loudly (503 naming the env var) instead of silently degrading
- Why deterministic chunk ids (`app{id}:chunk{n}`) make re-ingestion an upsert

**Likely interview questions:**

- "How do you chunk a resume and why that size?" — 800/120 overlap; coherence vs focus trade-off
- "How do you stop the LLM from hallucinating scores?" — evidence-only prompt + structured outputs + server-side schema clamping
- "What would you change for 10k resumes/day?" — queue + background workers, batch embeddings, semantic chunking, per-section indexes
- "How do you evaluate the scorer?" — gold set of (resume, job, expected band) pairs; agreement metrics; see evaluation harness when the orchestration pillar lands

---

## Bullet 2 — Multi-agent interview orchestration

> "Enhanced a multi-agent interview orchestration system, reducing manual
> screening effort by 40%."

**Code:**

| Piece | Where |
|---|---|
| LangGraph state machine | `backend/app/services/interview_graph.py` — plan/ask/evaluate/report nodes, conditional `decide_next` edge |
| Checkpointing (resumability) | `backend/app/services/interview_service.py` — state serialized to MySQL between HTTP turns |
| Two compiled entry points | `InterviewGraphs.start` (plan→ask) and `.turn` (evaluate→decide→ask\|report), shared nodes |
| Guardrails | answer length cap, off-topic streak counter (3 → early conclude), injection regex (`contains_injection`) |
| Monitoring | `interview_events` rows per LLM node: sizes, latency, outcome; `GET /interviews/{id}/events` |
| API | `backend/app/api/routes/interviews.py` |
| UI | `frontend/src/Interview.tsx` (transcript, answer box, final report) |

**Design decisions to talk about:**

- Why a graph, not an if/else loop: nodes are single-responsibility LLM steps; the
  conditional edge is pure code (no LLM), so flow decisions are deterministic and free
- Why manual DB checkpointing instead of LangGraph's MemorySaver: interviews outlive a
  process; stateless HTTP; restarts lose nothing (resumability is spec'd)
- Why one question per topic (structured interviews): fairness, comparability, and a
  bounded cost model — 3-5 LLM calls per interview
- Guardrails layered in code, not prompt-only: regex triage + evaluation flags + hard budget
- Monitoring without leaking prompts: sizes and latency recorded, never raw text

**Likely interview questions:**

- "What happens if the LLM fails mid-interview?" → node failure is recorded as an error
  event and surfaced as HTTP 502; the turn is not consumed
- "How would you make this real-time/voice?" → same engine, streaming transport (pillar 3)
- "How do you know the interview helped?" → correlate interview reports with final hiring
  decisions; that is the evaluation harness story

## Bullet 3 — Voice interview agents *(planned change)*

> "Built voice-based AI interview agents (speech-to-text, real-time streaming),
> shortlisting candidates concurrently; added guardrails, LLM evaluation, and
> monitoring."

Will implement Deepgram streaming STT/TTS with concurrent sessions. Code map lands
with its change.

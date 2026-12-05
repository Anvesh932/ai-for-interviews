# Architecture

> Visual diagrams: [`docs/diagrams/architecture.html`](diagrams/architecture.html)
> (system architecture, interview state machine, voice round-trip) —
> Mermaid source in [`docs/diagrams/architecture.mmd`](diagrams/architecture.mmd).

Last updated with the `add-voice-interview-agent` change. This document is the
10-minute version: what each service is, why it was chosen, and how they talk to
each other. Deeper per-feature docs land with their OpenSpec changes.

## Service map

```
┌──────────────┐   /api proxy (same-origin)   ┌───────────────┐
│   Frontend   │ ───────────────────────────► │    Backend    │
│ React + Vite │                              │ FastAPI :8000 │
│    :3000     │                              └──────┬────────┘
└──────────────┘                                     │
                                       ┌─────────────┴─────────────┐
                                       ▼                           ▼
                               ┌──────────────┐           ┌──────────────┐
                               │    MySQL     │           │   ChromaDB   │
                               │  :3306 (8.4) │           │  :8001 (v2)  │
                               │ candidates,  │           │  embeddings: │
                               │ jobs,        │           │  JDs, resume │
                               │ applications,│           │  chunks      │
                               │ interviews   │           └──────────────┘
                               └──────────────┘
```

All four services run under Docker Compose (`docker-compose.yml`).

## Port map

| Service | Host port | Container port | Notes |
|---|---|---|---|
| Frontend (Vite dev) | 3000 | 5173 | Proxies `/api/*` to the backend server-side |
| Backend (FastAPI) | 8000 | 8000 | Swagger at `/docs` |
| MySQL | 3306 | 3306 | Volume `mysql_data` |
| ChromaDB | 8001 | 8000 | Volume `chroma_data`; persistent mode on |

## Request flow (bootstrap skeleton)

1. Browser opens `localhost:3000` — Vite serves the React app.
2. App calls `/api/health` and `/api/ready` **same-origin**; Vite's dev proxy
   rewrites `/api/*` to `http://backend:8000` inside the Compose network. No
   CORS involvement in dev, by design.
3. `/health` answers immediately (liveness, zero dependencies).
   `/ready` checks MySQL (`SELECT 1`) and ChromaDB (`GET /api/v2/heartbeat`)
   and reports each dependency's state plus check duration.

## Decision table

| Decision | Choice | Alternative considered | Why this won |
|---|---|---|---|
| Relational DB | MySQL 8.4 | SQLite, PostgreSQL | Real schema design for candidates/jobs/interviews; SQLite is a file not a service; Postgres equally good but MySQL matches the author's stated stack |
| MySQL driver | `asyncmy` + SQLAlchemy async | `pymysql`/sync | FastAPI endpoints are async; no thread pool needed |
| Vector store | ChromaDB standalone container | FAISS in-process, Qdrant | Persistent + metadata filtering without operating a cluster; FAISS is an index library, not a database — persistence/ID mapping would be hand-rolled |
| Health vs ready | `/health` (liveness) vs `/ready` (readiness) | Single endpoint | Mirrors Kubernetes practice; liveness must never depend on a failing dep |
| Config | pydantic-settings, typed | dotenv + os.getenv | One validated object; typing catches mistakes; AI keys optional-but-loud by design |
| Frontend build | Vite + TS | CRA, Next.js | CRA deprecated; Next.js SSR unnecessary for an admin tool |
| CORS in dev | None (same-origin proxy) | Open CORS | Browser talks only to Vite; proxy talks to backend |
| LLM boundary | chat-completions + JSON schema, config-driven endpoint | OpenAI Responses API | Responses API is OpenAI-only; chat-completions JSON schema is spoken by OpenAI, Groq, Gemini-compat, OpenRouter, Ollama — provider swap is 3 env vars, Pydantic is the real gate |
| Async engine pool | NullPool | default QueuePool | asyncmy connections bind to their creating event loop; a pooled connection breaks under multiple loops (pytest-asyncio makes one per test) — SQLAlchemy's documented answer for multi-loop processes |

## Data model (current)

```
candidates ──< applications >── jobs
                  │
                  └──< resume_scores        (append-only, run_number per row)

applications own the resume:
  resume_text   — extracted full text (pypdf for PDFs)
  parsed_json   — LLM structured parse (name, contact, skills, experience, education)
```

## Resume pipeline (request flow)

```
upload (PDF/TXT) ─► extract text ─► LLM structured parse ─► stored on application
                        │
                        └─► chunk (~800 chars, 120 overlap) ─► embed (text-embedding-3-small)
                                   └─► ChromaDB `resume-chunks`
                                       (metadata: application_id, chunk_index;
                                        deterministic ids = upsert-safe re-ingestion)

score: JD ─► embed ─► top-k chunks for THIS application (metadata filter)
            └─► LLM rubric (skills / experience / education, evidence-cited)
                └─► resume_scores row (history preserved, model recorded)
```

## Interview orchestration (request flow)

```
start:  POST /applications/{id}/interviews
          └─ LangGraph.start:  plan_topics ─► ask_question ─► END
          (state checkpointed to MySQL; status = awaiting_answer)

turn:   POST /interviews/{id}/answer
          └─ LangGraph.turn:   evaluate_answer ─► decide_next (pure code, no LLM)
                                   ├─ next topic ─► ask_question ─► END
                                   └─ conclude ──► generate_report
          (off-topic streak ≥ 3 or topics exhausted → conclude)

monitoring: every LLM node writes an interview_events row (sizes, latency, outcome)
```

## Voice round-trip

```
browser MediaRecorder ─► POST /interviews/{id}/voice-answer (audio file)
    └─ STT at LLM_BASE_URL (Groq whisper-large-v3 free / Deepgram) ─► transcript
         └─ interview_service.submit_answer(transcript)   ← guardrails identical
              └─ engine turn: evaluate ─► decide ─► ask | report
                   └─ next question ─► TTS (edge-tts keyless / Deepgram aura) ─► base64 audio
                        └─ browser <audio> playback
```

The engine cannot tell a spoken answer from a typed one — the voice path is a wrapper,
not a fork. Streaming (websocket partials, barge-in) is the documented v2 upgrade; the
endpoint contract does not change.

Two properties worth noticing:

1. **The scoring prompt contains only the JD + retrieved chunks** — never the raw
   resume. Relevance comes from the vector query; that is the RAG contract.
2. **AI is optional-by-config.** Without `LLM_API_KEY`, ingestion still stores extracted
   text and locally-embedded chunks (keyless MiniLM); parsing/scoring/STT return HTTP 503
   naming the missing variable; TTS is keyless by default (edge-tts).

## CI (GitHub Actions)

`.github/workflows/ci.yml` runs on every push/PR:

- **backend-tests**: the 27-test pytest suite against real `mysql:8.4` and
  `chromadb/chroma` service containers — same one-time test-database grant as
  local setup, plus readiness waits before tests (Chroma ships no healthcheck)
- **frontend-build**: `npm ci && npm run build`

## How to run

```bash
cp .env.example .env    # fill in keys
docker compose up       # or: docker compose up -d mysql chroma, then run
                        # backend/frontend locally (see README)
```

Smoke test:

```bash
curl http://localhost:8000/health    # {"status":"ok"}
curl http://localhost:8000/ready     # {"checks":{"mysql":"up","chroma":"up"}}
```

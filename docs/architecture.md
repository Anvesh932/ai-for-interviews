# Architecture

Last updated with the `bootstrap-project-skeleton` change. This document is the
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

## Request flow (today)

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

## Data model (planned)

Lands with the resume-scoring change; shown here so the skeleton makes sense:

```
jobs          ──┐
applications  ──┼── candidates apply to jobs; each application carries a resume
candidates    ──┘        │
interviews    ◄──────────┘── scheduled per application, driven by the LangGraph
                              agent; scores written back per application
```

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

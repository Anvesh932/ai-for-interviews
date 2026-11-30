# Design

## Context

Empty repository; nothing built yet. Development happens on Windows; the project will be
cloned and run by others (recruiters, reviewers), so every service must start from a clean
machine with only Docker and Node installed. See proposal.md for motivation.

## Goals / Non-Goals

**Goals:**
- One-command startup of the full stack
- Backend/frontend skeletons with a working health contract
- Configuration and secrets hygiene from commit one
- A documented architecture that an interviewer can read in 10 minutes

**Non-Goals:**
- No business features (resume scoring, interviews, voice) in this change
- No production deployment configuration (no TLS, no replica sets)
- No CI/CD yet (added in a later change)

## Decisions

1. **MySQL 8 via Docker Compose, volume-mounted for persistence.**
   Alternative considered: SQLite — rejected because the resume/interview domain is
   relational and we want to demonstrate real schema design; Postgres — equally viable but
   MySQL is on the skills line of the project author's resume. asyncmy used as the async driver
   (SQLAlchemy async engine), matching FastAPI's async endpoints.
2. **ChromaDB run as a standalone container (`chromadb/chroma`), accessed over HTTP.**
   Alternative considered: embedded (in-process) Chroma — simpler, but a separate service
   mirrors how vector DBs are used in production and keeps the backend stateless. The backend
   talks to it through its HTTP API from a thin wrapper service.
3. **React 18 + Vite + TypeScript.** Alternative considered: CRA (used in the original
   work project) — deprecated; Vite is the current standard and starts faster.
4. **pydantic-settings for configuration.** One typed `Settings` object loaded from env vars;
   feature modules declare required keys, so missing keys fail loudly at point of use.
5. **Frontend dev server in Compose during development.** A production Dockerfile/nginx build
   comes later; for now the dev server proxies `/api` to the backend, keeping CORS simple.
6. **Health vs readiness split.** `/health` = process alive (liveness, no deps);
   `/ready` = dependencies checked (readiness). This mirrors Kubernetes practice and is a
   talking point in interviews.

## Risks / Trade-offs

- [Docker Desktop not installed/running on a contributor machine] → README lists the
  prerequisite and `docker compose up` fails with a clear message; MySQL port conflict with a
  local MySQL → port is configurable via `.env`.
- [Windows line endings / venv path issues] → `.gitattributes` forces LF for source files;
  backend uses `.venv` created from `requirements.txt`.
- [chromadb container image pulls slowly on first run] → documented; volume keeps subsequent
  starts fast.

## Migration Plan

Not applicable — greenfield. Rollback = revert the commit.

## Open Questions

None.

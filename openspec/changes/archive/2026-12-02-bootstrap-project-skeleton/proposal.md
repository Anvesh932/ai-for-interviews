# Proposal

## Why

The project starts from an empty repository. To deliver the three pillars (resume scoring,
interview orchestration, voice agent) in verifiable slices, we first need a runnable
end-to-end skeleton: frontend, backend, database, vector store, and orchestration, all
wired together and startable with a single command.

## What Changes

- Create the monorepo layout: `backend/` (FastAPI), `frontend/` (React + Vite), `docs/`, `openspec/`
- Add Docker Compose orchestration: MySQL 8, ChromaDB, FastAPI backend, React frontend dev server
- Backend skeleton: FastAPI app with config via pydantic-settings, health + readiness endpoints,
  SQLAlchemy async engine against MySQL, CORS for the frontend origin
- Frontend skeleton: Vite + React + TypeScript app that fetches the backend health endpoint
  and renders its status
- Project hygiene: `.gitignore`, `.env.example`, MIT `LICENSE`, seed `README.md` and
  `docs/architecture.md` explaining the layout and every infrastructure choice

## Capabilities

### New Capabilities
- `platform/bootstrap`: the runnable skeleton itself — service composition, configuration,
  health endpoints, and the contract that frontend and backend can reach each other

### Modified Capabilities

## Impact

- New code only; empty repository.
- Dependencies introduced: FastAPI, uvicorn, SQLAlchemy 2.x, asyncmy (MySQL driver),
  pydantic-settings, chromadb, langchain + langgraph, openai, deepgram-sdk (pinned in
  backend requirements); Vite, React 18, TypeScript in frontend.
- Docker required on the dev machine. Ports: 3000 (frontend), 8000 (backend), 3306 (MySQL),
  8001 (ChromaDB).

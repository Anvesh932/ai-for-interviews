# ai-for-interviews

An AI-powered HR screening platform: LLM resume parsing and scoring, multi-agent
interview orchestration, and voice-based interview agents — built as a personal,
deeply documented project to demonstrate every design decision end to end.

> Work in progress. The bootstrap skeleton lands first; the three pillars
> (resume scoring, interview orchestration, voice agents) follow as separate
> OpenSpec changes.

## Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | React 18 + Vite + TypeScript | Modern, fast dev server, typed UI |
| Backend | FastAPI (Python) | Async, typed, auto OpenAPI docs |
| Database | MySQL 8 (Docker) | Relational fit for candidates/jobs/interviews |
| Vector store | ChromaDB (Docker) | Persistent, metadata filtering, zero-infra |
| AI framework | LangChain / LangGraph | Declarative pipelines and agent graphs |
| LLM | OpenAI | Parsing, scoring, question generation, evaluation |
| Voice | Deepgram | Streaming STT/TTS for the voice interview agent |

## Quickstart

Prerequisites: Docker Desktop, Node 18+, Python 3.11+ (for running tests outside Docker).

```bash
cp .env.example .env        # then fill in API keys
docker compose up           # starts mysql, chroma, backend, frontend
```

- Frontend: http://localhost:3000 (shows live platform status)
- Backend API: http://localhost:8000
- API docs (Swagger): http://localhost:8000/docs

Smoke test: `curl http://localhost:8000/ready` →
`{"checks":{"mysql":"up","chroma":"up"}}`

Docs: [architecture](docs/architecture.md) · design decisions, port map,
request flow, and the reasoning behind every infrastructure choice.

## Repository layout

```
backend/    FastAPI app, services, models, tests
frontend/   React (Vite + TS) app
docs/       Architecture, design decisions, resume-bullet mapping
openspec/   Spec-driven change proposals and living specifications
```

## License

MIT — see [LICENSE](LICENSE).

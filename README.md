# ai-for-interviews

An AI-powered HR screening platform: LLM resume parsing and scoring, multi-agent
interview orchestration, and voice-based interview agents — built as a personal,
deeply documented project to demonstrate every design decision end to end.

> All three pillars are implemented, tested (27 backend tests, CI on GitHub
> Actions), and spec-driven via OpenSpec.

## Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | React 18 + Vite + TypeScript | Modern, fast dev server, typed UI |
| Backend | FastAPI (Python) | Async, typed, auto OpenAPI docs |
| Database | MySQL 8 (Docker) | Relational fit for candidates/jobs/interviews |
| Vector store | ChromaDB (Docker) | Persistent, metadata filtering, zero-infra |
| AI framework | LangChain / LangGraph | Declarative pipelines and agent graphs |
| LLM | Groq (OpenAI-compatible) | Parsing, scoring, question generation, evaluation |
| Voice | Groq Whisper (STT) + edge-tts (TTS) | Batch round-trip; Deepgram & streaming as config/v2 options |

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

Knowledge graph: [graphify-out/graph.html](graphify-out/graph.html) · an interactive
map of the whole repo (1,009 nodes — code, docs, specs, infra — clustered into
communities), with [GRAPH_REPORT.md](graphify-out/GRAPH_REPORT.md) listing hub
abstractions and cross-community bridges. Regenerate with the
[graphify](https://github.com/Graphify-Labs/graphify) tool.

## What works today

- **Screening pipeline (resume bullet 1):** create a job, create a candidate, upload a
  PDF/TXT resume — text extracted, LLM-parsed into structured JSON, chunked and embedded
  into ChromaDB; scoring retrieves evidence by job description and persists a rubric score
  with full history.
- **Interview orchestration (resume bullet 2):** LangGraph state machine with
  pure-code control flow, guardrails (answer cap, off-topic early conclude, injection
  flagging), MySQL checkpointing between turns, and per-node monitoring events.
- **Voice round-trip (resume bullet 3):** record an answer in the browser, Deepgram/Groq
  Whisper transcribes it, the same guarded engine evaluates it, the next question is
  synthesized and played back.

## Free provider stack

The demo runs end-to-end with **one free key** ([console.groq.com](https://console.groq.com)):
Groq serves the LLM (`openai/gpt-oss-120b`) and Whisper STT on the same key,
embeddings are local MiniLM (keyless), TTS is edge-tts (keyless). Any
OpenAI-compatible provider (OpenAI, Gemini, OpenRouter, Ollama) is a config swap
(`LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`). Without any key, ingestion still works
(keyless embeddings) and AI steps return an explicit 503 naming the env var.

```bash
curl -X POST http://localhost:8000/jobs -H 'Content-Type: application/json' \
  -d '{"title":"ML Engineer","description":"Python, PyTorch, RAG"}'
curl -X POST http://localhost:8000/applications -F candidate_id=1 -F job_id=1 -F resume=@resume.pdf
curl -X POST http://localhost:8000/applications/1/score
```

Backend tests: `cd backend && .venv/Scripts/python -m pytest tests -q` (27 tests, fake
LLM/embeddings against real MySQL + Chroma). One-time setup for the test database:

```bash
docker exec aifi-mysql sh -c "mysql -uroot -p\"\$MYSQL_ROOT_PASSWORD\" -e \
  \"GRANT ALL PRIVILEGES ON ai_interviews_test.* TO '\$MYSQL_USER'@'%';\""
```

## Repository layout

```
backend/    FastAPI app, services, models, tests
frontend/   React (Vite + TS) app
docs/       Architecture, design decisions, resume-bullet mapping
openspec/   Spec-driven change proposals and living specifications
```

## License

MIT — see [LICENSE](LICENSE).

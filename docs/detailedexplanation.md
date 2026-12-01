# Detailed Explanation — How ai-for-interviews Actually Works

Companion to `understanding.md` (the short version). This goes deep: every
stage of the system, what the technology is, why we chose it, how it works
under the hood, and where the real code lives. All numbers and file paths are
the *actual* ones in this repo.

---

# Part 1 — The problem and the shape of the solution

## 1.1 Why a plain LLM fails at both jobs

For **screening**: a model given only "resume vs job description" will
hallucinate strengths ("strong Kubernetes experience") that appear nowhere in
the resume, because it is pattern-matching job keywords, not reading evidence.

For **interviewing**: a free-running chat agent has three fatal properties —

1. the *candidate* can steer it ("actually, let's talk about my side project
   instead"),
2. there is no deterministic record of why the interview went the way it did,
3. failure modes (injection, rambling) have no enforcement point.

## 1.2 The three layers of the system

```
┌──────────────────────────────────────────────────────────────┐
│ React + Vite frontend (jobs / candidates / scores / interviews / voice)
├──────────────────────────────────────────────────────────────┤
│ FastAPI routes (screening.py, interviews.py, voice.py)
├──────────────────────────────────────────────────────────────┤
│ Services: resume_parser, scoring, vector_store, interview_graph,
│           interview_service, voice, embeddings
├──────────────────┬──────────────────────┬────────────────────┤
│ MySQL 8 (domain  │ ChromaDB (evidence   │ AI boundary
│ + checkpoints +  │ vectors + metadata   │ (LLM / STT / TTS,
│ events)          │ filter)              │ provider-agnostic)
└──────────────────┴──────────────────────┴────────────────────┘
```

The AI boundary is the design decision that makes the free path possible:
every model call goes through `app/core/ai.py::parse_structured` (LLM) or
`app/services/voice.py` (STT/TTS) or `app/services/embeddings.py` (vectors).
Providers are environment variables, never code.

---

# Part 2 — Pillar 1: resume parsing and scoring

Code: `app/services/resume_parser.py`, `app/services/vector_store.py`,
`app/services/scoring.py`, `app/api/routes/screening.py`.

## 2.1 The parse step

`extract_text(filename, data)` pulls text from PDF (pypdf) or plain text —
empty files are a 422, never a silent success. `parse_resume` then sends the
raw text to the LLM as a structured-output request and receives a validated
`ParsedResume`: name, contact, skills, experience, education. The Pydantic
schema `ParsedResume` is *both* the LLM contract and the API contract — one
source of truth, no translation layer between "what the model returned" and
"what the database stores".

If the LLM key is missing, the application row (with extracted text) is still
created and **chunks are still embedded and stored** (embeddings are keyless by
default). Parsing is the only step that degrades — loudly.

## 2.2 Why embeddings are local by default

`app/services/embeddings.py` default path loads `all-MiniLM-L6-v2`
(sentence-transformers, ~80 MB, 384 dims, normalized) into a lazy singleton.
For resume-scale text (a few hundred chunks, each ≤800 chars) CPU latency is
tens of milliseconds per chunk — irrelevant next to the LLM round-trip. It is
keyless, offline, and free; `EMBEDDINGS_PROVIDER=openai` switches to
`text-embedding-3-small` for the production-shaped path.

The trade-off is honest and worth stating in interviews: MiniLM is a weaker
encoder than OpenAI's models. For *this* task — matching job-description
queries against short resume chunks — it is more than sufficient, and the
retrieval rubric (score from retrieved chunks only) contains the damage of any
single bad match.

## 2.3 The vector store wrapper

`app/services/vector_store.py` is a ~130-line httpx wrapper over Chroma's raw
REST API instead of the `chromadb` pip client. Why: the pip client is
version-coupled to the server release; three operations cover the whole app:

- `get_or_create_collection(name) → collection_id`
- `upsert_chunks(collection_id, ids, documents, metadatas, embeddings)`
- `query_chunks(collection_id, embedding, n_results, where)`

`chunk_text(text, chunk_size=800, overlap=120)` cuts the resume so no idea is
split at a boundary. Chunk ids are deterministic —
`f"app{application_id}:chunk{n}"` — which makes re-uploads **upserts**, not
duplicates. `retrieve_evidence` always filters by `application_id` metadata, so
one candidate's evidence can never leak into another's score.

## 2.4 The scoring step and the audit trail

`score_application` embeds the job description, retrieves the top chunks, and
prompts the LLM with a rubric that says score from RETRIEVED RESUME EVIDENCE
only. The result is a `Recommendation` (overall score, per-criterion scores,
strengths, gaps, recommendation).

Scores are **append-only**: each run gets the next `run_number` for that
application (computed with a `MAX(run_number)` query inside the same
transaction). Nothing is overwritten — the full scoring history is the audit
trail, and the UI shows it as a history panel.

---

# Part 3 — Pillar 2: LangGraph interview orchestration

Code: `app/services/interview_graph.py`, `app/services/interview_service.py`,
`app/api/routes/interviews.py`.

## 3.1 The graph

Two compiled graphs share the node functions (LangGraph 0.2 does not support
multiple entry points in one compiled graph):

```
start graph:  plan_topics → ask_question
turn graph:   evaluate_answer → decide_next → (ask_question | generate_report)
```

The state is a `TypedDict` (InterviewState): job description, resume evidence,
topics, current topic index, turn count, off-topic streak, evaluations, the
current question, and a control `status`.

The nodes:

| Node | LLM? | What it does |
|---|---|---|
| `plan_topics` | yes | 3–5 topics probing job requirements AND claimed experience |
| `ask_question` | yes | one question for the current topic |
| `evaluate_answer` | yes | score 0–10, on_topic flag, feedback, red flags |
| `decide_next` | **no** | pure code: advance topic, continue, or conclude |
| `generate_report` | yes | final report from all evaluations |

## 3.2 Why decide_next is pure code (the important design point)

If the model decided whether to continue, a candidate could talk it into
"one more question" forever, and you could never unit-test the control flow.
Here, `decide_next` reads structured state: topic exhausted? advance. 3
consecutive off-topic answers? early conclude. It is deterministic, tested,
and it is the reason the interview can be reasoned about as a machine.

## 3.3 Guardrails — enforced outside the model

- **Answer cap**: >5,000 characters is a 422 before the model ever sees it.
- **Off-topic limit**: `OFF_TOPIC_LIMIT = 3`; `decide_next` ends the interview
  on the third consecutive off-topic answer.
- **Injection flagging**: `contains_injection` regex-checks for
  "ignore your instructions", "you are now", etc. A flagged answer still gets
  evaluated, but the guardrail appends a red flag to the evaluation — detection
  is not censorship, it is annotation, which keeps the interview fair and the
  log honest.

## 3.4 Checkpointing and monitoring

LangGraph's memory checkers are in-process; interviews here are **HTTP
request-scoped**, so `interview_service` serializes the state dict to
`graph_state_json` on the Interview row after every turn, and deserializes it
for the next turn. Effect: a durable, resumable state machine that survives
restarts — and turn history in MySQL for free.

Monitoring: every LLM node calls a `recorder(node, input_chars, output_chars,
latency_ms, outcome)` which becomes an `InterviewEvent` row — sizes and
latency, **no raw prompts**. Events are buffered during graph execution (the
interview row doesn't exist yet on the start call) and flushed right after the
row is inserted. `GET /interviews/{id}/events` replays the audit trail.

---

# Part 4 — Pillar 3: the voice round-trip

Code: `app/services/voice.py`, `app/api/routes/voice.py`.

## 4.1 The endpoint

`POST /interviews/{id}/voice-answer` (multipart: audio file) does:

```
audio bytes → transcribe_audio (STT) → submit_answer (the SAME engine:
                                          guardrails, graph, checkpointing)
            → synthesize_speech (TTS, spoken next question)
            → JSON snapshot + base64 audio
```

The critical property: **voice is a transport, not a separate brain.** The
transcribed text goes through the identical `submit_answer` path as typed
input, so every guardrail and audit event applies. There is a test proving an
injection attack via voice is flagged exactly like a typed one.

## 4.2 STT and TTS providers

- STT: OpenAI-compatible `POST {LLM_BASE_URL}/audio/transcriptions` with
  `STT_MODEL=whisper-large-v3` — Groq serves this on the same free key. A
  silent/unintelligible recording is a 422 with a clear message, not a
  hallucinated question.
- TTS: `edge-tts` (keyless, streams mp3 chunks) by default;
  `TTS_PROVIDER=deepgram` selects Deepgram aura when a key is configured.

Both calls are `async` so the route never blocks the event loop on network
I/O. Websocket streaming STT/TTS (real-time barge-in) is the documented v2
path — the batch round-trip was chosen for v1 because it is testable and the
engine boundary is identical.

---

# Part 5 — The AI boundary and the free stack

## 5.1 parse_structured

`app/core/ai.py::parse_structured` calls `chat.completions.create` with
`response_format: {"type": "json_schema", ...}` and validates the response
against the pydantic schema. Two details worth explaining:

1. **Why chat-completions and not OpenAI's Responses API**: JSON-schema
   structured output over chat completions is the protocol OpenAI, Groq,
   Gemini's compatibility layer, OpenRouter, and Ollama all speak. The
   Responses API is OpenAI-only — using it would have welded the demo to one
   provider.
2. **Pydantic is the real gate.** A provider that ignores the schema, or
   returns loose JSON, produces a `AIUnavailableError` (HTTP 502) — never
   silently wrong data. The schema sent to the provider is sanitized
   recursively with `additionalProperties: false` so OpenAI strict mode
   accepts it.

## 5.2 The failure contract

| Situation | Error | HTTP |
|---|---|---|
| Key not configured | `MissingAIKeyError` / `MissingSpeechKeyError`, naming the env var | 503 |
| Provider call failed (network/quota/schema) | `AIUnavailableError` / `VoiceProviderError` | 502 (or 422 for silent audio) |

This is why the demo can be handed to anyone: with no keys, every AI feature
returns a *loud, self-diagnosing* error instead of hanging or lying.

## 5.3 The free path in one table

| Capability | Env vars | Free default |
|---|---|---|
| LLM | `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` | Groq, openai/gpt-oss-120b |
| Embeddings | `EMBEDDINGS_PROVIDER`, `EMBEDDINGS_MODEL` | local, all-MiniLM-L6-v2 |
| STT | `STT_MODEL` (at `LLM_BASE_URL`) | whisper-large-v3 (Groq, same key) |
| TTS | `TTS_PROVIDER`, `TTS_VOICE` | edge-tts, en-US-AriaNeural |

---

# Part 6 — Testing strategy

`backend/tests/` — 27 tests, real MySQL and real Chroma, fakes only for the
model calls.

## 6.1 The fake seam

`tests/fakes.py::FakeOpenAI` mimics the chat-completions structured-output
shape: `client.chat.completions.create(...)` returns the scripted result
serialized as JSON, and the real `parse_structured`-equivalent pydantic
validation runs on it. `FakeEmbeddings` produces deterministic normalized
hash-vectors. Tests monkeypatch `get_llm_client`/`parse_structured` at the
importing module's namespace (functions are imported by value — patch the
consumer, not the producer).

## 6.2 Isolation rules (both learned the hard way)

- Tests use a dedicated `ai_interviews_test` database — an early run once
  dropped dev tables.
- Tests use their own Chroma collection (`CHROMA_COLLECTION=resume-chunks-test`)
  — test embeddings are 64-dim fakes, and creating the dev collection with them
  poisoned it for the 384-dim local model (dimension is baked into a collection
  at first write).

## 6.3 What the tests prove

- Domain: duplicate emails 409, missing entities 404, score-without-resume 409.
- Pipeline: parse → chunks → retrieval filter → append-only score history;
  embeddings persist even with no LLM key; 503 names the env var.
- Interviews: full scripted run to concluded; off-topic early conclude;
  injection flagged; answer cap 422; state checkpointed across turns.
- Voice: round-trip STT→engine→TTS; injection via voice flagged; silent audio
  422; 503 without key; two concurrent sessions interleaved (the fake script
  order matches request order — a lesson in itself).

---

# Part 7 — Ops: how it runs

CI (`.github/workflows/ci.yml`): every push runs the full pytest suite against
real MySQL 8.4 and Chroma service containers plus a frontend build. Two lessons
live in that file: the one-time test-database grant, and readiness waits before
tests because Chroma's image ships no healthcheck. The CI run also caught the
NullPool lesson (asyncmy connections bind to their creating event loop) — see
`docs/code-walkthrough.md` §A8b.

`docker-compose.yml`: mysql 8.4 (healthcheck via `mysqladmin ping`), chroma
(healthcheck via `/dev/tcp` bash probe — the image has no curl/wget), backend
(FastAPI + uvicorn, waits for both), frontend (node:20-alpine running Vite,
proxying `/api` same-origin to the backend through `BACKEND_PROXY_TARGET` —
deliberately not `VITE_`-prefixed, because Vite inlines those into the browser
bundle and the proxy target must never ship client-side).

One-time migration when embeddings changed dimension: the Chroma volume was
wiped (dimension is collection-wide). The Hugging Face model cache is a compose
volume so MiniLM (~80 MB) survives container restarts.

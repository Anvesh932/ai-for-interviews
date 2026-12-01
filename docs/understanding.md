# Interview Prep — ai-for-interviews, Explained Simply

Everything this project does, in plain language, with the "why" behind every
decision — written so you can explain it and defend it in an interview.

---

## 1. The one-sentence pitch

"We built an AI hiring copilot: it reads a resume, scores it against a job with
evidence it can point to, then runs a full voice-capable technical interview
with that candidate — a multi-agent orchestration with guardrails, an audit
trail, and a completely free demo path that runs on one signup."

## 2. The problem it attacks

Hiring screeners and interviewers face three recurring failure modes:

1. **Resume screening is vibes-based.** A human skims for keywords. A plain LLM
   is better but still makes things up — it will happily praise experience the
   candidate doesn't have.
2. **Interviews are inconsistent.** Every interviewer asks different questions,
   and there's no structured record of *why* someone was scored the way they
   were.
3. **AI demos cost money.** Most projects are welded to one paid provider, so
   the "demo" path is either expensive or doesn't run at all.

So the three pillars of the project map one-to-one to those problems:

| Pillar | Problem it fixes | Resume bullet it backs |
|---|---|---|
| Resume scoring with RAG | evidence-based screening | Built an AI resume parsing and scoring pipeline (RAG) |
| LangGraph interview orchestration | consistent, auditable interviews | Designed an LLM agent workflow |
| Deepgram/free voice round-trip | voice interviews at scale | Developed real-time voice agents |

## 3. The core idea of pillar 1: scoring with evidence, not vibes

A language model alone will invent facts about a resume. RAG fixes that:

1. The resume PDF is parsed into text and cut into ~800-character chunks.
2. Each chunk is embedded (a local MiniLM model — no API key) and stored in
   ChromaDB, a vector database.
3. When scoring, we **retrieve** only the chunks actually relevant to the job
   description, and paste those into the scoring prompt: "Score using ONLY this
   evidence."
4. The score comes back structured (Pydantic-validated), with strengths, gaps,
   and a recommendation — and every run is appended to an audit history.

Think of it as an open-book exam: the model still writes the sentences, but
only from the pages we hand it.

## 4. The core idea of pillar 2: an interview as a state machine, not a chat

The interview is a **LangGraph state machine**, not a free-running chatbot:

```
plan_topics → ask_question → (wait for answer) → evaluate_answer →
decide_next → ask_question ... → generate_report → concluded
```

Why it matters:

- The interview **stops being a conversation the candidate can steer**. A pure
  code node (`decide_next`) decides whether to continue, move to the next
  topic, or end — the LLM never gets to decide "should we keep going?".
- Guardrails are enforced *outside* the model: answers are capped at 5,000
  characters, three consecutive off-topic answers end the interview early, and
  answers that look like prompt injection ("ignore your instructions…") are
  flagged and attached as red flags to the evaluation.
- Every LLM node writes a **monitoring event** (node name, input/output size,
  latency, outcome) — with no raw prompts stored. The interview is auditable
  after the fact without storing anyone's text.
- State is checkpointed to MySQL between HTTP requests, so an interview
  survives a server restart and every turn is a clean, resumable transaction.

## 5. The core idea of pillar 3: one engine, two transports

The voice endpoint (`POST /interviews/{id}/voice-answer`) is a batch
round-trip: audio in → transcribe (Deepgram/Groq Whisper) → **the same
interview engine** handles the answer (all guardrails apply identically — an
injection attack via voice is caught by the same regex as typed text) → next
question synthesized (edge-tts free, or Deepgram aura) → audio back.

The point worth saying in interviews: voice is a **transport**, not a separate
brain. Websocket streaming is documented as the v2 upgrade path.

## 6. The free provider stack (and why it's a feature, not a hack)

Every AI capability sits behind a config-driven boundary:

| Capability | Free path (default) | Paid path (config change) |
|---|---|---|
| LLM | Groq, gpt-oss-120b (free key) | OpenAI / Gemini / OpenRouter / Ollama |
| Embeddings | local MiniLM (keyless, offline) | OpenAI text-embedding-3-small |
| STT | Groq whisper-large-v3 (same free key) | any OpenAI-compatible endpoint |
| TTS | edge-tts (keyless) | Deepgram aura |

Structured outputs use `chat.completions` + JSON schema — the protocol every
OpenAI-compatible provider speaks — with **Pydantic validation as the real
gate**, so a lenient provider can't poison the pipeline. Swapping providers is
three environment variables, zero code changes.

## 7. The stack, in one line each

- **FastAPI + SQLAlchemy (async) + MySQL 8** — the domain: jobs, candidates,
  applications, scores, interviews, turns, events.
- **ChromaDB (HTTP API via a thin httpx wrapper)** — resume evidence vectors,
  with metadata filtering so we only ever retrieve *this* application's chunks.
- **LangGraph** — the interview state machine.
- **React + Vite + TypeScript** — the screener UI: jobs, candidates, resume
  upload, score history, interview transcript, record-and-playback voice.
- **Docker Compose** — MySQL, Chroma, backend, frontend with healthchecks.
- **GitHub Actions CI** — the full test suite runs against real MySQL/Chroma
  containers on every push; the badge on the repo is the proof.
- **pytest — 27 tests** — against real MySQL and Chroma, with the LLM/STT/TTS
  faked at exactly one seam each.

## 8. The numbers worth memorizing

- 27 backend tests, all passing in ~80 s
- 2,600+ lines of backend code
- Resume chunking: 800-char chunks, 120-char overlap
- Guardrails: 5,000-char answer cap, 3-strike off-topic early conclude
- Embeddings: all-MiniLM-L6-v2, 384 dimensions, normalized
- Monitoring events: per LLM node — input/output chars, latency, outcome

## 9. The five questions you should be able to answer

1. **"Why RAG for resume scoring?"** — Because the score must be *evidence
   based and auditable*. The rubric prompt says "use ONLY the retrieved
   chunks", so a gap claim can be traced to what was actually in the resume.
2. **"Why LangGraph and not a chat loop?"** — Because control flow must be
   code, not the model. The decide_next node is deterministic; the LLM decides
   *what* to ask, never *whether* to continue.
3. **"Why MySQL checkpointing?"** — So an interview is a durable state machine
   across HTTP requests and restarts; also gives us turn history for free.
4. **"Why is your test strategy credible?"** — Real MySQL + real Chroma, fake
   LLM/voice at exactly one seam each; dedicated test database AND test vector
   collection so tests never touch dev data (learned that the hard way).
5. **"How does it run free?"** — Groq free tier (LLM + STT), local MiniLM
   embeddings, edge-tts TTS. One key total; the paid paths are a config swap.

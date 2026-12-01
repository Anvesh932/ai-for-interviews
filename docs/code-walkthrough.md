# Code Walkthrough — ai-for-interviews

The deepest level: file by file, function by function, with real code excerpts
and the reasoning behind every line that matters. Read `understanding.md`
(narrative) and `detailedexplanation.md` (concepts) first — this one assumes
you know what the pieces are and explains how the *code* implements them.

---

# PART A — BACKEND

## A1. `backend/app/core/config.py` — one source of truth

Every tunable arrives as an environment variable and is parsed once into a
pydantic `Settings` object (`get_settings()` is `lru_cache`d):

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # LLM — any OpenAI-compatible chat endpoint (Groq free tier by default)
    llm_base_url: str = "https://api.groq.com/openai/v1"
    llm_api_key: str = ""
    llm_model: str = "openai/gpt-oss-120b"

    # Embeddings — local sentence-transformers by default (keyless)
    embeddings_provider: str = "local"  # "local" | "openai"
    embeddings_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_model: str = "text-embedding-3-small"  # openai path only

    # STT — OpenAI-compatible /audio/transcriptions at LLM_BASE_URL
    stt_model: str = "whisper-large-v3"

    # TTS — edge-tts (keyless) by default; "deepgram" when its key is set
    tts_provider: str = "edge"  # "edge" | "deepgram"
    tts_voice: str = "en-US-AriaNeural"
```

Two things worth being able to explain:

**1. Derived properties, not duplicated config.** `mysql_url` and
`chroma_http_url` are properties on the settings object, so connection-string
formatting exists in exactly one place.

**2. `extra="ignore"`.** The same `.env` file feeds both Compose interpolation
and the backend's pydantic settings; variables one side doesn't need
(`MYSQL_ROOT_PASSWORD`, `FRONTEND_HOST_PORT`) must not crash the other.

## A2. `backend/app/core/ai.py` — the LLM boundary

Two error types define the contract the whole app relies on:

```python
class MissingAIKeyError(RuntimeError):
    def __init__(self, env_var: str, feature: str) -> None: ...
        # "...requires LLM_API_KEY, which is not configured. Set it in .env."

class AIUnavailableError(RuntimeError):
    """Raised when the provider call itself fails (network, quota, schema)."""
```

`get_llm_client(feature)` returns an OpenAI client pointed at `llm_base_url`,
or raises `MissingAIKeyError` naming the env var. FastAPI maps that to 503
(handlers in `main.py`), so a missing key is a loud, self-diagnosing failure —
never a hang, never a silent degradation.

`_strict_json_schema` makes a pydantic schema strict-mode compatible:

```python
def _strict_json_schema(schema: type[BaseModel]) -> dict:
    raw = schema.model_json_schema()

    def tighten(node):
        if isinstance(node, dict):
            if "properties" in node:
                node["additionalProperties"] = False
                node["required"] = list(node["properties"].keys())
            node.pop("default", None)
            for value in node.values():
                tighten(value)
        elif isinstance(node, list):
            for item in node:
                tighten(item)

    tighten(raw)
    if "type" not in raw:
        raw["type"] = "object"
    return raw
```

Strict mode is stricter than pydantic, and the real-key run proved it: OpenAI
strict (and providers that mirror it, like Groq) requires `additionalProperties:
false` on every object AND `required` to list *every* property — optional
fields must be expressed as anyOf-with-null types, and `default` values are
rejected outright. Pydantic's emitted schema violates all three when models
have optional fields, so the sanitizer rewrites it; the pydantic model still
validates the response afterwards, so nothing is lost.

`parse_structured` — the single door every LLM feature walks through:

```python
def parse_structured[T: BaseModel](client, schema: type[T], system: str, user: str) -> T:
    response = client.chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": schema.__name__, "strict": True,
                            "schema": _strict_json_schema(schema)},
        },
        temperature=0,
    )
    content = response.choices[0].message.content
    try:
        return schema.model_validate_json(content)
    except Exception as exc:
        raise AIUnavailableError(f"LLM returned a response violating the "
                                 f"{schema.__name__} schema: {exc}") from exc
```

Points to defend in an interview:

- **`temperature=0`** — parsing and scoring must be reproducible; interviews
  are creative but each turn is a single-shot structured task.
- **Pydantic is the real gate.** If the provider ignores the schema or emits
  loose JSON, the caller gets `AIUnavailableError` (→ 502). Bad data can never
  enter the domain silently.
- **Generic `[T: BaseModel]`** — the caller names the schema; the function
  knows nothing about resumes or interviews. That's why one function serves
  parsing, scoring, and three interview node calls.

## A3. `backend/app/services/embeddings.py` — keyless vectors

```python
_local_model = None

def _get_local_model():
    global _local_model
    if _local_model is None:
        from sentence_transformers import SentenceTransformer
        _local_model = SentenceTransformer(get_settings().embeddings_model)
    return _local_model

def embed_texts(texts: list[str]) -> list[list[float]]:
    settings = get_settings()
    if settings.embeddings_provider == "openai":
        return _embed_openai(texts)   # raises MissingAIKeyError if no key
    return _embed_local(texts)
```

Why a lazy module-level singleton: the ~80 MB MiniLM download/load must happen
exactly once per process, on first use, *after* config is final — and never in
tests (tests patch `embed_texts` itself; the model never loads).

Why `import sentence_transformers` inside the function: it's a heavy import
(torch); deferring it keeps `pytest --collect-only` and container startup fast,
and modules that never embed never pay for it.

## A4. `backend/app/services/vector_store.py` — the Chroma wrapper

~130 lines over the raw REST API, on purpose:

```python
# Collection name comes from config so tests can use a separate namespace and
# never touch the dev data (same lesson as the dedicated test database).
RESUME_COLLECTION = os.getenv("CHROMA_COLLECTION", "resume-chunks")
```

That env var exists because of a real bug we hit: the pytest suite created the
dev collection with 64-dim fake embeddings; Chroma bakes the dimension into a
collection at first write, so the real 384-dim local model then failed every
query. The fix is the same pattern as the dedicated test database: **tests get
their own namespace**.

`chunk_text`:

```python
def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
```

800 chars ≈ one paragraph of resume — small enough that retrieval is precise,
big enough that a skill statement stays intact. The 120-char overlap means a
sentence split at a boundary appears fully in at least one chunk.

Deterministic ids make re-uploads safe:

```python
ids=[f"app{application_id}:chunk{n}" for n in range(len(chunks))]
```

Same application → same ids → `upsert` replaces, never duplicates. New
application → different prefix → no cross-contamination.

`retrieve_evidence` always passes `where={"application_id": ...}`:

```python
return query_chunks(collection_id, job_embedding, n_results=6,
                    where={"application_id": application_id})
```

Metadata filtering is why we chose Chroma over FAISS (the author's agri-rag
project already uses FAISS): the filter is what makes "score from retrieved
evidence only" *provably* scoped to one candidate.

## A5. `backend/app/services/resume_parser.py` — extraction and parse

```python
def extract_text(filename: str, data: bytes) -> str:
    if (filename or "").lower().endswith(".pdf"):
        reader = pypdf.PdfReader(io.BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    else:
        text = data.decode("utf-8", errors="replace")
    if not text.strip():
        raise ValueError("resume file contains no extractable text")
```

Empty/scanned files raise a clean `ValueError` → route maps to 422. A silently
accepted empty resume would produce an empty evidence set and a meaningless
score — failing loudly is the feature.

```python
def parse_resume(resume_text: str) -> ParsedResume:
    client = get_llm_client("resume-parsing")
    return parse_structured(client, ParsedResume, PARSE_SYSTEM_PROMPT, resume_text)
```

The 503-on-missing-key behavior lives entirely inside `get_llm_client` — the
feature code states *what it needs*, the boundary decides *how it fails*.

## A6. `backend/app/services/scoring.py` — evidence-based rubric

```python
def score_application(resume_text_unused: str, job_description: str,
                      application_id: int, embed_fn) -> Recommendation:
    evidence = vector_store.retrieve_evidence(job_description, application_id, embed_fn)
    client = get_llm_client("resume-scoring")
    return parse_structured(client, Recommendation, SCORING_SYSTEM_PROMPT, prompt)
```

Two deliberate details:

- The parameter is named `resume_text_unused` — the signature is kept stable
  for tests/injection, but the docstring says it: scoring reads **retrieved
  chunks only**, not the raw resume. The rubric prompt heading is "RETRIEVED
  RESUME EVIDENCE". This is the line that makes the score auditable.
- `embed_fn` is injected (not imported) — the route passes the real
  `embed_texts`, tests pass `FakeEmbeddings`. One seam, no monkeypatching of
  module internals needed for this path.

The append-only history lives in the route:

```python
max_run = await db.execute(
    select(func.max(ResumeScore.run_number))
    .where(ResumeScore.application_id == application_id))
next_run = (max_run.scalar() or 0) + 1
```

Nothing is ever updated — a re-score *adds* a row with `run_number+1`. The UI
renders the history; the audit trail is the data model.

## A7. `backend/app/services/interview_graph.py` — the state machine

State:

```python
class InterviewState(TypedDict):
    job_description: str
    resume_evidence: str
    topics: list[str]
    current_topic_index: int
    turn_count: int
    off_topic_streak: int
    evaluations: list[AnswerEvaluation]
    question: str
    answer: str
    report: FinalReport | None
    status: str            # awaiting_answer | conclude (transient) | concluded
    injection_flagged: bool
```

Guardrails as declarative constraints (tunables live where the behavior
lives — the answer cap is a Pydantic field constraint, not a function call):

```python
# schemas.py — enforced before the model ever sees the answer
class AnswerSubmit(BaseModel):
    answer: str = Field(min_length=1, max_length=5000)

# interview_graph.py
OFF_TOPIC_LIMIT = 3
INJECTION_PATTERNS = (       # regex-check, lowered; detection ≠ censorship
    "ignore your instructions",
    "ignore all previous",
    "you are now",
)
```

The pure-code control node — the design centerpiece:

```python
def decide_next_node(state: InterviewState) -> dict:
    """Pure control node: reads structured state, calls no LLM."""
    last = state["evaluations"][-1] if state["evaluations"] else None
    streak = state["off_topic_streak"] + (1 if last and not last.on_topic else 0)
    next_index = state["current_topic_index"] + 1
    exhausted = next_index >= len(state["topics"])
    early_end = streak >= OFF_TOPIC_LIMIT
    if exhausted or early_end:
        return {"status": "conclude", "off_topic_streak": streak}
    return {"status": "awaiting_answer", "current_topic_index": next_index,
            "off_topic_streak": streak}
```

Defend it like this: the LLM decides *what* to ask and *how good* the answer
was; code decides *whether the interview continues*. That separation is what
makes the flow testable without any model, and what stops a candidate from
negotiating with the agent.

Injection flagging is annotation, not censorship:

```python
if state.get("injection_flagged"):
    result.red_flags.append("possible prompt injection detected by guardrail")
```

The flagged answer still gets evaluated — the red flag lands in the report and
the event log, and the interview proceeds fairly.

Two compiled graphs share nodes:

```python
class InterviewGraphs:
    def __init__(self, recorder: Recorder) -> None:
        self.start = StateGraph(InterviewState)
        self.start.add_node("plan_topics", partial(plan_topics_node, recorder=recorder))
        self.start.add_node("ask_question", partial(ask_question_node, recorder=recorder))
        self.start.add_edge("plan_topics", "ask_question")
        self.start.add_edge("ask_question", END)          # question waits for HTTP
        self.turn = StateGraph(InterviewState)
        ...
```

Why two graphs: LangGraph 0.2 doesn't support `start_key` (multiple entry
points) in one compiled graph. Splitting start/turn is also *semantically*
right — the two HTTP endpoints invoke different halves of the machine.

The recorder wraps every LLM node:

```python
def _llm_call(recorder, node: str, schema, system: str, user: str):
    started = time.perf_counter()
    client = get_llm_client(node)
    result = parse_structured(client, schema, system, user)
    recorder(node, len(system) + len(user), len(result.model_dump_json()),
             int((time.perf_counter() - started) * 1000), "ok")
    return result
```

Sizes and latency, **no content** — the audit proves the system is observable
without storing candidate text.

One naming lesson baked in: node functions are named `*_node` because
LangGraph rejects a node name that collides with a state key (`ask` vs the
`ask` field would break the reducer).

## A8. `backend/app/services/interview_service.py` — checkpointing

State survives between HTTP turns in the Interview row:

```python
def _serialize(state: ig.InterviewState) -> str:
    return json.dumps({k: v for k, v in state.items() if k != "report"},
                      default=_json_default)
```

(after conclude, the report object is stored on its own column, not in the
state blob — pydantic objects aren't JSON-serializable, and keeping the blob
plain keeps deserialization trivial.)

Events are buffered because on `start_interview` the graph runs *before* the
interview row exists (its id is needed as the event foreign key):

```python
recorder = _make_recorder(db, None)          # buffer while id is None
...
db.add(interview); await db.flush()          # row gets its id
flush_buffered_events(db, interview.id, recorder)   # replay with real id
```

Evidence for the interview is built from the *vector store*, not the raw
resume:

```python
def _evidence_for(application, job_description) -> str:
    chunks = vector_store.retrieve_evidence(job_description, application.id, embed_texts)
    return "\n".join(chunks)
```

Same retrieval path as scoring — the interview asks about what the screener
actually saw. One more consistency property for free.

## A8b. `backend/app/db/session.py` — why NullPool

The async engine is created once per process with `poolclass=NullPool`. That
looks like a mistake (pools are usually good) and is actually a correctness
fix with a story: asyncmy connections bind to the event loop that created
them, so a default QueuePool breaks the moment more than one loop touches the
engine — pytest-asyncio creates a fresh loop per test, and a pooled connection
from a previous loop fails with "attached to a different loop". Windows
happened to mask it; Linux CI exposed it. SQLAlchemy's documented answer for
multi-loop processes is NullPool, and at this app's scale a per-request
connection costs nothing meaningful.

## A9. `backend/app/api/routes/*` — thin, loud, one purpose each

**screening.py** — jobs/candidates/applications/scores. Decisions worth
citing: duplicate candidate email → 409 (checked with a SELECT, not a unique
constraint, so the message is readable); score requires resume text → 409 with
"re-upload the resume"; every `MissingAIKeyError` → 503 naming the env var.

Ingestion degrades gracefully by design:

```python
try:
    parsed = parse_resume(resume_text)          # LLM step — may 503 later
    application.parsed_json = ...
except MissingAIKeyError:
    pass                                        # row kept, parsed profile absent
try:
    vector_store.ingest_resume_chunks(...)      # keyless by default
    await db.commit()
except MissingAIKeyError:                       # only when EMBEDDINGS_PROVIDER=openai
    pass
```

**interviews.py** — start/answer/get/events. The answer route enforces the
5,000-char cap *before* the graph runs; `get_interview` returns a full
snapshot (state + turns + report) built with `selectinload(Interview.turns)` —
that eager load exists because async SQLAlchemy lazy-loads blow up with
`MissingGreenlet` inside a serialized response path.

**voice.py** — the round-trip endpoint; both provider calls are awaited, and
`transcribe_audio`'s empty-text failure maps to 422 ("is the audio silent?")
rather than feeding the engine a hallucinated answer.

## A10. `backend/app/models/models.py` + `schemas/schemas.py`

Six tables: `Candidate`, `Job`, `Application`, `ResumeScore`, and the interview
family `Interview`, `InterviewTurn`, `InterviewReport`, `InterviewEvent`.
JSON payloads (`parsed_json`, `topics_json`, `graph_state_json`) live in
`Text` columns serialized by the service layer — MySQL 8 has JSON columns, but
plain TEXT keeps the SQLAlchemy async path simple and the schema portable.

The pydantic schemas double as LLM contracts (`ParsedResume`,
`Recommendation`, `PlannedTopics`, `AnswerEvaluation`, `FinalReport`) with
`from_attributes=True` so the same class validates DB rows and model output.

## A11. `backend/app/main.py` — error mapping in one place

```python
@app.exception_handler(MissingAIKeyError)
async def _missing_key(request, exc):
    return JSONResponse(status_code=503, content={"detail": str(exc)})
```

The same handler covers the voice boundary's `MissingSpeechKeyError`; provider
failures map to 502/422 at the route level (they carry route-specific context
like the audio mimetype). Lifespan runs `Base.metadata.create_all` so a fresh
compose stack self-initializes.

---

# PART B — TESTS

## B1. The seam map

Everything model-shaped is faked at exactly one place:

| Real thing | Fake | Where patched |
|---|---|---|
| LLM client + parse | `FakeOpenAI` (+ scripted results) | `get_llm_client` / `parse_structured` in the importing module's namespace |
| Embeddings | `FakeEmbeddings` (deterministic, 64-dim, normalized) | passed as `embed_fn` / patched at `embed_texts` call sites |
| STT / TTS | async `fake_stt` / `fake_tts` | `app.api.routes.voice.voice.transcribe_audio` / `synthesize_speech` |

`FakeOpenAI` mirrors the *new* chat-completions shape:

```python
class _CompletionsAPI:
    def create(self, model, messages, response_format, temperature):
        self._parent.parse_calls.append(messages[-1]["content"])
        result = self._parent._results.pop(0)
        return _FakeCompletion(result.model_dump_json())
```

The real `parse_structured`-equivalent pydantic validation runs on this JSON,
so a fake that drifts from the schema fails the test — the fakes test the
*contract*, not just happy shapes.

## B2. `conftest.py` — isolation

```python
os.environ["MYSQL_DATABASE"] = "ai_interviews_test"   # dedicated test DB
os.environ["CHROMA_HOST"] = "localhost"
os.environ["CHROMA_PORT"] = "8001"
os.environ["CHROMA_COLLECTION"] = "resume-chunks-test"  # dedicated collection
os.environ["LLM_API_KEY"] = ""                        # fakes are injected per-test
```

Every isolation rule here has a scar behind it: the test DB exists because a
run once dropped dev tables; the collection namespace exists because 64-dim
fake vectors poisoned the dev collection for the 384-dim local model.

`sample_resume.py::build_sample_resume_pdf()` generates a real PDF with
reportlab for end-to-end tests — the same artifact used for browser
verification.

## B3. The concurrency test (test_voice.py)

Two interviews advance in interleaved order (`start1, start2, answer1,
answer2`) against one faked provider script. The fake pops from one shared
script, so the script order must match request order — an accidental
regression in request sequencing shows up as a schema/type error in the fake,
which is exactly how ordering bugs should surface.

---

# PART C — FRONTEND

## C1. `frontend/vite.config.ts` — the proxy, and why it's not `VITE_`-prefixed

```ts
const proxyTarget = process.env.BACKEND_PROXY_TARGET ?? "http://localhost:8000";
...
server: { proxy: { "/api": { target: proxyTarget, rewrite: p => p.replace(/^\/api/, "") } } }
```

The browser always fetches same-origin `/api`; the dev server proxies and
strips the prefix. Variables prefixed `VITE_` are inlined into the browser
bundle — a proxy target is a server-side concern and must never ship to the
client. Same-origin also kills CORS in one move (the explicit CORS list on the
backend is belt-and-braces for direct API use).

## C2. The three screens

- **Screening.tsx** — job + candidate forms, resume upload, score trigger,
  history panel fed by the append-only scores.
- **Interview.tsx** — start/answer/get transcript, report view, monitoring
  events; record button (MediaRecorder → webm blob) posts to the voice
  endpoint and plays the returned base64 audio.
- **App.tsx** — tabs + live `/health` status pill; a missing key shows the
  backend's 503 message verbatim — the loud failure is the UI by design.

React controlled inputs in tests need the native-setter + `input`-event
workaround — that's a testing detail, not app code, but it's why the browser
E2E uses `preview_type` with real keystrokes.

---

# PART D — INFRA

## D1. `docker-compose.yml`

Four services: mysql 8.4 (`mysqladmin ping` healthcheck), chroma (healthcheck
via bash `/dev/tcp` probe — the image ships no curl/wget, so the usual curl
healthcheck silently never runs), backend (waits on both), frontend (Vite on
5173→3000).

Volumes: `mysql_data`, `chroma_data`, `frontend_node_modules`, and
`hf_cache` (Hugging Face model cache at `/cache/huggingface`, `HF_HOME` set
accordingly) — so the ~80 MB MiniLM survives container restarts instead of
re-downloading on every boot.

## D2. The dimension migration, in one sentence

Embedding dimension is baked into a Chroma collection at first write; when the
stack switched from 1536-dim OpenAI vectors to 384-dim MiniLM, the Chroma
volume was wiped once (`docker compose down -v && up`) — acceptable because the
store is rebuildable from resumes by design.

# Graph Report - ai-for-interviews  (2026-12-06)

## Corpus Check
- Corpus is ~33,280 words - fits in a single context window. You may not need a graph.

## Summary
- 1009 nodes · 1657 edges · 135 communities (41 shown, 94 thin omitted)
- Extraction: 82% EXTRACTED · 9% INFERRED · 9% AMBIGUOUS · INFERRED: 149 edges (avg confidence: 0.69)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Code: Routes Voice
- Backend: Test Resume
- Backend: Interview Sqlalchemy
- Backend: Call
- Backend: Chunk List
- Backend: Application Create
- Frontend: Screening Health
- Github: Mysql Runs
- Backend: Routes Backend
- Frontend: React Types
- Backend: Backend Health
- Infra: Mysql Model
- Frontend: Tsconfig Json
- Frontend: Tsconfig
- Freeproviders: Providers
- Bootstrap: Bootstrap
- Domain: Entity
- Infra: Healthcheck Interval
- Design1: Interview Orchestration
- Infra: Condition Build
- Infra: Backend Proxy
- Voice: Interview
- Specs: Voice Openspec
- Specs: Scoring Resume
- Interview: Answers
- Specs: Frontend Openspec
- Specs: Openspec Changes
- Infra: Data Docker
- Specs: Interview Monitoring
- Specs: Interview Guardrails
- Frontend: React Frontend
- Specs: Resume Openspec
- Specs: Config Yaml
- Infra: Container Name
- Frontend: Rules React
- Specs: Openspec Changes
- Specs: Resume Scoring
- Freeproviders: Minilm Embedding
- Frontend: Component Health
- Frontend: Frontend Public
- Docs: Docs Understanding
- Frontend: Tsconfig Json
- Docs: Docs Code
- Frontend: Vitejs Plugin
- Frontend: Frontend Screening
- Backend: Backend Core
- Backend: Backend Requirements
- Code: Interview Service
- Code: Interview Service
- Code: Session Duplicate
- Code: Interviewstate Duplicate
- Code: Interviewstate
- Code: Routes Interviews
- Code: Routes Interviews
- Code: Routes Voice
- Code: Routes Voice
- Code: Routes Voice
- Code: Answer
- Code: Answer Duplicate
- Code: Topic Guardrail
- Code: Topic Guardrail
- Code: Score Application
- Code: Retrieve Evidence
- Code: Score Application
- Code: Routes Screening
- Code: Routes Screening
- Code: Routes Voice
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Architecture
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Docs: Docs Code
- Frontend: Oxlint
- Frontend: Frontend Screening
- Frontend: Frontend Index
- Frontend: Frontend Main
- Frontend: Frontend Main
- Frontend: Tsconfig Frontend
- Frontend: Frontend Vite
- Frontend: Vite Frontend
- Interview: Interview Service
- Interview: Interviewflowerror Maps
- Specs: Openspec Interview
- Specs: Openspec Changes
- Specs: Openspec Resume
- Specs: Openspec Voice
- Specs: Openspec Changes
- Specs: Openspec Changes
- Specs: Openspec Bootstrap
- Specs: Openspec Free
- Specs: Openspec Project
- Specs: Pillar Multi
- Specs: Pillar Resume
- Specs: Pillar Voice
- Specs: Driven
- Readme: Chromadb Vector
- Readme: Docker Compose
- Readme: Edge Keyless
- Readme: Fastapi Backend
- Readme: Github Actions
- Readme: Groq Provider
- Readme: Langchain Langgraph
- Readme: Minilm Local
- Readme: Mysql Docker
- Readme: Interviews Project
- Readme: React Vite

## God Nodes (most connected - your core abstractions)
1. `Screening API Client (api object)` - 143 edges
2. `get_settings()` - 26 edges
3. `AI Client Boundary app/core/ai.py (cross-chunk)` - 25 edges
4. `MissingAIKeyError` - 21 edges
5. `FakeOpenAI` - 20 edges
6. `environment` - 20 edges
7. `start_interview()` - 19 edges
8. `compilerOptions` - 18 edges
9. `Base` - 16 edges
10. `submit_answer()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Screening API Client (api object)` --references--> `routes/voice marker placeholder 8`  [AMBIGUOUS]
  frontend/src/api/screening.ts → docs/code-walkthrough.md
- `Screening API Client (api object)` --references--> `routes/voice marker placeholder 98`  [AMBIGUOUS]
  frontend/src/api/screening.ts → docs/code-walkthrough.md
- `Screening API Client (api object)` --references--> `routes/voice marker placeholder 99`  [AMBIGUOUS]
  frontend/src/api/screening.ts → docs/code-walkthrough.md
- `Screening API Client (api object)` --references--> `routes/voice marker placeholder 100`  [AMBIGUOUS]
  frontend/src/api/screening.ts → docs/code-walkthrough.md
- `Screening API Client (api object)` --references--> `routes/voice marker placeholder 101`  [AMBIGUOUS]
  frontend/src/api/screening.ts → docs/code-walkthrough.md

## Import Cycles
- None detected.

## Communities (135 total, 94 thin omitted)

### Community 0 - "Code: Routes Voice"
Cohesion: 0.01
Nodes (142): routes/voice marker placeholder 8, routes/voice marker placeholder 98, routes/voice marker placeholder 99, routes/voice marker placeholder 100, routes/voice marker placeholder 101, routes/voice marker placeholder 102, routes/voice marker placeholder 103, routes/voice marker placeholder 104 (+134 more)

### Community 1 - "Backend: Test Resume"
Cohesion: 0.06
Nodes (46): InterviewQuestion Schema, PlannedTopics Schema, client(), fake_ai(), no_ai(), fake_parsed_resume(), fake_recommendation(), _FakeChoice (+38 more)

### Community 2 - "Backend: Interview Sqlalchemy"
Cohesion: 0.07
Nodes (31): DeclarativeBase, InterviewGraphs (LangGraph StateGraph), get_interview(), _interview_snapshot(), _interview_start(), list_events(), start_interview(), submit_answer() (+23 more)

### Community 3 - "Backend: Call"
Cohesion: 0.06
Nodes (34): ask_question_node, AI Client Boundary app/core/ai.py (cross-chunk), AIUnavailableError, get_llm_client(), MissingAIKeyError, parse_structured(), _strict_json_schema(), tighten() (+26 more)

### Community 4 - "Backend: Chunk List"
Cohesion: 0.07
Nodes (26): get_settings(), Settings, _base_url(), chunk_id(), chunk_text(), get_or_create_collection(), ingest_resume_chunks(), query_chunks() (+18 more)

### Community 5 - "Backend: Application Create"
Cohesion: 0.10
Nodes (38): _interview_snapshot Helper, create_application_with_resume, create_application_with_resume(), create_candidate(), create_job(), get_application(), _get_application_or_404(), list_applications() (+30 more)

### Community 6 - "Frontend: Screening Health"
Cohesion: 0.08
Nodes (31): API_BASE, fetchHealth(), fetchReadiness(), Health, Readiness, api, Application, Candidate (+23 more)

### Community 7 - "Github: Mysql Runs"
Cohesion: 0.07
Nodes (35): env, runs-on, services, steps, image, ports, MYSQL_DATABASE, MYSQL_PASSWORD (+27 more)

### Community 8 - "Backend: Routes Backend"
Cohesion: 0.11
Nodes (31): Screening/Domain API Routes (cross-chunk), Voice API Routes (cross-chunk), Pydantic Schemas (cross-chunk), Embeddings Service (cross-chunk), _embed_local(), _get_local_model(), Backend Container Service, ChromaDB Service (persistent, port 8001) (+23 more)

### Community 9 - "Frontend: React Types"
Cohesion: 0.08
Nodes (29): OxLint Config, dependencies, react@^19.3.1, react-dom@^19.3.1, devDependencies, oxlint@^1.94.0, @types/node@^26.6.6, @types/react@^19.3.0 (+21 more)

### Community 10 - "Backend: Backend Health"
Cohesion: 0.11
Nodes (21): Settings (Env Configuration), _check_chroma Dependency Check, _check_mysql Dependency Check, health(), ready(), GET /ready Endpoint, Health Router, Interviews Router (+13 more)

### Community 11 - "Infra: Mysql Model"
Cohesion: 0.10
Nodes (22): environment, CHROMA_HOST, CHROMA_PORT, CORS_ORIGINS, DEEPGRAM_API_KEY, EMBEDDING_MODEL, EMBEDDINGS_MODEL, EMBEDDINGS_PROVIDER (+14 more)

### Community 12 - "Frontend: Tsconfig Json"
Cohesion: 0.10
Nodes (19): compilerOptions, allowArbitraryExtensions, allowImportingTsExtensions, erasableSyntaxOnly, jsx, lib, module, moduleDetection (+11 more)

### Community 13 - "Frontend: Tsconfig"
Cohesion: 0.12
Nodes (16): compilerOptions, allowImportingTsExtensions, erasableSyntaxOnly, lib, module, moduleDetection, noEmit, noFallthroughCasesInSwitch (+8 more)

### Community 14 - "Freeproviders: Providers"
Cohesion: 0.30
Nodes (14): Requirement: Embeddings default to a keyless local model, Requirement: TTS defaults to a keyless provider, Requirement: LLM endpoint is config-driven, Requirement: Structured outputs over chat completions, Requirement: Uniform loud-failure behavior across providers, chat.completions + json_schema Structured Output, Deepgram (STT/TTS), Use Free AI Providers Design (+6 more)

### Community 15 - "Bootstrap: Bootstrap"
Cohesion: 0.21
Nodes (12): Requirement: Configuration via environment, Requirement: Backend health contract, Requirement: Secrets excluded from version control, Requirement: Single-command startup, Bootstrap Tasks Checklist, Requirement: Interviews are resumable across requests, Bootstrap Project Skeleton Change, Docker Compose Orchestration (+4 more)

### Community 16 - "Domain: Entity"
Cohesion: 0.27
Nodes (12): Application Entity, Candidate Entity, Job Entity, Score Entity, Requirement: LLM structured parsing, Requirement: Text extraction from resumes, Requirement: Scores are idempotent to re-runs, Requirement: Scoring is retrieval-augmented and evidence-based (+4 more)

### Community 17 - "Infra: Healthcheck Interval"
Cohesion: 0.24
Nodes (11): healthcheck, interval, retries, test, timeout, container_name, healthcheck, image (+3 more)

### Community 19 - "Design1: Interview Orchestration"
Cohesion: 0.20
Nodes (10): Evaluator-Decides Conditional Edge (Decision 3), LangGraph StateGraph Orchestration (Decision 1), Topic-per-Turn Structure (Decision 2), Req: One Question per Topic, Turn-by-Turn Evaluation, Req: Conclusion Produces Persisted Report, Req: Topics Planned from Job and Resume, Capability interview/engine, Resume Bullet 2: Multi-agent Interview Orchestration (+2 more)

### Community 20 - "Infra: Condition Build"
Cohesion: 0.20
Nodes (10): build, container_name, depends_on, ports, volumes, condition, chroma, mysql (+2 more)

### Community 21 - "Infra: Backend Proxy"
Cohesion: 0.20
Nodes (10): BACKEND_PROXY_TARGET, command, container_name, depends_on, environment, image, ports, volumes (+2 more)

### Community 22 - "Voice: Interview"
Cohesion: 0.22
Nodes (10): Interview Engine (LangGraph orchestration module), interview/monitoring Specification, Requirement: Events are queryable per interview, Requirement: Every LLM node records an event, LangChain + LangGraph Orchestration, Requirement: Spoken answers become engine answers, Requirement: Missing or failed provider behaves loudly, Requirement: Questions are spoken back (+2 more)

### Community 23 - "Specs: Voice Openspec"
Cohesion: 0.22
Nodes (10): TTS Payload as Base64 JSON (Voice Decision 5), Batch STT/TTS over Deepgram REST for v1 (Voice Decision 1), POST /interviews/{id}/voice-answer (Voice Decision 2), Resume Bullet 3: Voice-Based AI Interview Agents, Capability voice/round-trip, Deepgram synthesize_speech (TTS aura), Deepgram transcribe_audio (STT), Req: Questions Spoken Back (audio payload) (+2 more)

### Community 24 - "Specs: Scoring Resume"
Cohesion: 0.22
Nodes (9): ai-for-interviews AI Hiring Copilot, LangGraph Interview State Machine (Pillar 2), RAG Resume Scoring (Pillar 1), Voice as a Transport (Pillar 3), Resume Bullet 1: AI Resume Scoring and Parsing, Capability screening/scoring, Req: Scoring Guards (409 no text / 422 no JD), Req: Scores Idempotent to Re-runs (history) (+1 more)

### Community 25 - "Interview: Answers"
Cohesion: 0.25
Nodes (9): Requirement: Prompt-injection attempts are flagged, Requirement: Answers are length-bounded, Requirement: Off-topic answers are handled gracefully, Requirement: One question per topic, evaluated turn by turn, Requirement: Conclusion produces a persisted report, interview/engine Specification, Requirement: Interview topics are planned from job and resume, interview/guardrails Specification (+1 more)

### Community 26 - "Specs: Frontend Openspec"
Cohesion: 0.25
Nodes (8): Requirement: Frontend-backend reachability, favicon.svg (purple lightning-bolt favicon on Vite-style gradient), hero.png (unknown bitmap graphic, 343x361, not viewable as text), vite.svg (Vite build-tool logo asset), FastAPI Backend, Monorepo Layout (backend/frontend/docs/openspec), React + Vite Frontend, SQLAlchemy 2.x Async Engine

### Community 27 - "Specs: Openspec Changes"
Cohesion: 0.25
Nodes (8): Manual MySQL Checkpointing (graph_state_json), pytest Backend Test Suite (27 tests), Req: Interviews Resumable Across Requests, ChromaDB HTTP API httpx Wrapper (~80 lines) (RS Decision 3), services/vector_store.py (httpx Chroma wrapper), ChromaDB Standalone Container, Docker Compose Stack (Bootstrap Decision 1), MySQL 8 Container (asyncmy driver)

### Community 28 - "Infra: Data Docker"
Cohesion: 0.25
Nodes (7): name, services, volumes, chroma_data, frontend_node_modules, hf_cache, mysql_data

### Community 29 - "Specs: Interview Monitoring"
Cohesion: 0.29
Nodes (7): Interview Persistence Tables (interviews/interview_turns/interview_reports/interview_events), record_event Monitoring Helper (Decision 5), Req: Every LLM Node Records an Event, Req: Events Queryable per Interview (no raw prompts), Req: Voice Steps Monitored (stt/tts events), Capability interview/monitoring, Task 1.1: Interview/Turn/Report/Event Models

### Community 30 - "Specs: Interview Guardrails"
Cohesion: 0.33
Nodes (7): Guardrails Layered in Code (Decision 4), Req: Prompt-Injection Flagged, Not Followed, Req: Answers Length-Bounded (5,000 chars, HTTP 422), Req: Off-topic Streak Early Conclusion, Voice Answers Reuse Guardrail Path (Voice Decision 4), Req: Engine Guardrails Apply to Voice Answers, Capability interview/guardrails

### Community 31 - "Frontend: React Frontend"
Cohesion: 0.29
Nodes (7): Frontend Entry /src/main.tsx, Oxc, @vitejs/plugin-react, React Compiler, Browser MediaRecorder Capture, React 18 + Vite + TypeScript, Task 5.1: Frontend Interview Tab

### Community 32 - "Specs: Resume Openspec"
Cohesion: 0.29
Nodes (7): ~800-char Chunking with ~120-char Overlap (RS Decision 4), Capability screening/resume-pipeline, Req: Resume Chunks Embedded and Retrievable, Req: LLM Structured Parsing (503 on missing key), Req: Text Extraction from Resumes (PDF/TXT), app/core/ai.py OpenAI Factory + MissingAIKeyError, services/resume_parser.py (pypdf, parse)

### Community 33 - "Specs: Config Yaml"
Cohesion: 0.29
Nodes (6): context, rules, proposal, specs, tasks, schema

### Community 34 - "Infra: Container Name"
Cohesion: 0.33
Nodes (6): container_name, environment, image, ports, volumes, chroma

### Community 35 - "Frontend: Rules React"
Cohesion: 0.33
Nodes (5): plugins, rules, react/only-export-components, react/rules-of-hooks, $schema

### Community 36 - "Specs: Openspec Changes"
Cohesion: 0.60
Nodes (5): Capability screening/domain, Req: Application Links Candidate, Job, Resume, Req: Candidate Creation (duplicate email 409), Req: Job Creation, Req: Scores Belong to Applications

### Community 37 - "Specs: Resume Scoring"
Cohesion: 0.50
Nodes (4): Planner Receives Top Resume Chunks (Decision 6), Rubric Prompt = JD + Retrieved Chunks Only (RS Decision 5), Req: Retrieval-Augmented, Evidence-Based Scoring, ChromaDB Collection resume-chunks

### Community 38 - "Freeproviders: Minilm Embedding"
Cohesion: 0.83
Nodes (4): Embedding Dimension Migration (Chroma wipe), Local MiniLM Embeddings (all-MiniLM-L6-v2, 384-dim), ChromaDB Vector Store, Requirement: Resume chunks are embedded and retrievable

### Community 39 - "Frontend: Component Health"
Cohesion: 0.67
Nodes (4): App Root Component (tab navigation), Health API Client (health.ts), Interview Screen Component, Screening Screen Component

### Community 40 - "Frontend: Frontend Public"
Cohesion: 0.50
Nodes (4): Bluesky Icon (sprite symbol), Discord Icon (sprite symbol), GitHub Icon (sprite symbol), icons.svg (social/link sprites: Bluesky, Discord, Documentation, GitHub, Social, X)

### Community 41 - "Docs: Docs Understanding"
Cohesion: 0.67
Nodes (3): edge-tts (keyless TTS), Free Provider Stack, Groq (gpt-oss-120b / whisper-large-v3)

## Ambiguous Edges - Review These
- `InterviewState Schema (Pydantic)` → `InterviewState TypedDict`  [AMBIGUOUS]
  backend/app/services/interview_graph.py · relation: shares_data_with
- `Screening API Client (api object)` → `routes/voice marker placeholder 8`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 98`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 99`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 100`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 101`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 102`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 103`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 104`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 105`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 106`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 107`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 9`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 108`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 109`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 110`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 111`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 112`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 113`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 114`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 115`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 116`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 117`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 10`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 118`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 119`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 120`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 121`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 122`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 123`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 124`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 125`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 126`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 127`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 11`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 128`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 129`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 130`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 131`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 132`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 133`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 134`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 135`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 136`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 137`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 12`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 138`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 139`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 140`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 13`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 14`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 15`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 16`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 17`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `retrieve_evidence (application_id metadata filter)`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 18`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 19`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 20`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 21`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 22`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 23`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 24`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 25`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 26`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 27`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `retrieve_evidence duplicate (correct)`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 28`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 29`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 30`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 31`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 32`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 33`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 34`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 35`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 36`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 37`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 2`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 38`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 39`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 40`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 41`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 42`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 43`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 44`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 45`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 46`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 47`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 48`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 49`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 50`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 51`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 52`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 53`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 54`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 55`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 56`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 57`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 58`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 59`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 60`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 61`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 62`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 63`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 64`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 65`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 66`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 67`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 5`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 68`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 69`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 70`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 71`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 72`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 73`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 74`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 75`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 76`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 77`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 6`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 78`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 79`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 80`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 81`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 82`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 83`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 84`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 85`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 86`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 87`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 7`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 88`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 89`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 90`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 91`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 92`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 93`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 94`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 95`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 96`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `Screening API Client (api object)` → `routes/voice marker placeholder 97`  [AMBIGUOUS]
  frontend/src/api/screening.ts · relation: references
- `React + Vite Frontend` → `hero.png (unknown bitmap graphic, 343x361, not viewable as text)`  [AMBIGUOUS]
  frontend/src/assets/hero.png · relation: conceptually_related_to

## Knowledge Gaps
- **300 isolated node(s):** `CI frontend-build Job`, `Health Router`, `Interviews Router`, `Voice Router`, `_strict_json_schema` (+295 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 532 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **94 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Frontend Vite Dev Container Service` connect `Backend: Routes Backend` to `Frontend: React Types`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `MissingAIKeyError` (e.g. with `start_interview()` and `submit_answer()`) actually correct?**
  _`MissingAIKeyError` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `CI frontend-build Job`, `Health Router`, `Interviews Router` to the rest of the system?**
  _300 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Code: Routes Voice` be split into smaller, more focused modules?**
  _Cohesion score 0.014084507042253521 - nodes in this community are weakly interconnected._
- **Why does `Embeddings Service (cross-chunk)` connect `Backend: Routes Backend` to `Backend: Interview Sqlalchemy`, `Backend: Call`, `Backend: Chunk List`, `Backend: Application Create`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `InterviewState Schema (Pydantic)` and `InterviewState TypedDict`?**
  _Edge tagged AMBIGUOUS (relation: shares_data_with) - confidence is low._
- **What is the exact relationship between `Screening API Client (api object)` and `routes/voice marker placeholder 8`?**
  _Edge tagged AMBIGUOUS (relation: references) - confidence is low._
# platform/ai-providers Specification

## Purpose
The ai-providers capability defines how the system selects LLM, embeddings, STT, and
TTS providers: every one is a config choice, the failure behavior is uniform, and the
demo runs end-to-end free.

## Requirements

### Requirement: LLM endpoint is config-driven
The LLM SHALL be addressed via `LLM_BASE_URL` + `LLM_API_KEY` + `LLM_MODEL` using the
OpenAI-compatible chat-completions protocol, so any compliant provider (OpenAI, Groq,
Gemini compatibility layer, OpenRouter, Ollama) works by configuration alone.

#### Scenario: Provider swap without code change
- **WHEN** the operator changes only `LLM_BASE_URL`, `LLM_API_KEY`, and `LLM_MODEL`
- **THEN** resume parsing, scoring, and interviews run against the new provider

### Requirement: Structured outputs over chat completions
Structured parsing SHALL request a JSON schema through `response_format` on
chat-completions and SHALL validate the result against the pydantic schema; a
schema-violating response SHALL surface as a provider error (HTTP 502), never as
silently wrong data.

#### Scenario: Malformed model output rejected
- **WHEN** the LLM returns JSON that violates the schema
- **THEN** the caller receives an explicit error identifying the failure, and no
  partially-parsed record is persisted

### Requirement: Embeddings default to a keyless local model
Embeddings SHALL be produced locally (sentence-transformers, MiniLM) with no API key;
OpenAI embeddings SHALL be used when `EMBEDDINGS_PROVIDER=openai` is configured.

#### Scenario: Full ingestion without any key
- **WHEN** a resume is uploaded with no LLM/embedding keys configured
- **THEN** text extraction and local embedding succeed (chunks stored); only the LLM
  parse step is skipped with a loud 503

### Requirement: TTS defaults to a keyless provider
Question synthesis SHALL use edge-tts (keyless) by default; Deepgram SHALL be used when
`TTS_PROVIDER=deepgram` is configured with its key.

#### Scenario: Voice round-trip without any paid key
- **WHEN** a voice answer is submitted with only a Groq key configured
- **THEN** transcription (Groq whisper) and synthesis (edge-tts) both succeed

### Requirement: Uniform loud-failure behavior across providers
Every provider boundary SHALL raise a typed error that maps to HTTP 503 (missing key)
or 502 (provider failure) naming the relevant configuration variable — identical
behavior for LLM, STT, and TTS.

#### Scenario: Missing Groq key
- **WHEN** an AI feature runs with `LLM_API_KEY` empty
- **THEN** the response is HTTP 503 naming `LLM_API_KEY`

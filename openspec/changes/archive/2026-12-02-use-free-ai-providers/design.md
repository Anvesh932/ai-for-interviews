# Design

## Context

Three pillars are built on OpenAI (Responses API, embeddings) and Deepgram (TTS). The
demo path must be free; the paid paths must remain one config switch away.

## Goals / Non-Goals

**Goals:**
- One-key free path: Groq (LLM + Whisper STT), local embeddings, edge-tts
- Provider swap by config only — zero code changes to switch providers
- Uniform failure semantics across all four boundaries

**Non-Goals:**
- Multi-provider fan-out or fallback chains
- Async/batched embedding pipelines
- Local STT/TTS (faster-whisper/Piper) — documented as options, not implemented

## Decisions

1. **chat.completions + `response_format: json_schema` replaces `responses.parse`.**
   The Responses API is OpenAI-only; chat-completions JSON schema is spoken by every
   OpenAI-compatible provider. Pydantic validates the result regardless of provider,
   so a lenient provider cannot poison the pipeline. Trade-off: OpenAI's "strict"
   guarantees apply only on OpenAI — the validation layer is ours.
2. **Strict-schema sanitizer:** `model_json_schema()` output gets
   `additionalProperties: false` recursively before sending, so OpenAI strict mode
   accepts it and other providers ignore the extra field.
3. **Local embeddings by default (sentence-transformers, all-MiniLM-L6-v2, 384-dim).**
   Keyless, offline, fast on CPU for resume-scale text, and aligns with the author's
   Hugging Face skills. OpenAI embeddings remain selectable for the production-shaped
   path. Trade-off: MiniLM is weaker than text-embedding-3-small — acceptable for
   resume chunks; noted in docs.
4. **STT via the same OpenAI-compatible base URL** (`/audio/transcriptions`,
   `STT_MODEL=whisper-large-v3` default for Groq). One key covers LLM + STT.
5. **TTS via edge-tts by default** (keyless Microsoft neural voices) with Deepgram
   selectable. Trade-off: edge-tts is a community package — acceptable for a demo;
   documented risk.
6. **Embedding dimension migration:** Chroma collections are dimension-locked. The
   compose volume is wiped once when switching to 384-dim local vectors (documented;
   no production data exists yet).
7. **HF model cache as a compose volume** so container restarts don't re-download
   MiniLM (~80 MB).

## Risks / Trade-offs

- [Groq rate limits on free tier] → fine for demo-scale traffic; the boundary makes
  upgrading to paid keys a config change
- [edge-tts is unofficial] → quality fallback: set `TTS_PROVIDER=deepgram`; long-term:
  Piper (local) is the keyless alternative
- [json_schema support varies by provider] → pydantic validation is the real gate;
  documented per-provider notes in README
- [torch in the Docker image] → +~800 MB; accepted for the resume-aligned local
  embeddings story

## Migration Plan

1. Update `.env` (new variable names), wipe the Chroma volume once (`docker compose
   down -v` then `up`), rebuild backend image.
2. Rollback: revert commit, restore old `.env` keys, wipe volume again (dimension
   mismatch otherwise).

## Open Questions

None.

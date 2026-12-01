# Proposal

## Why

The project needs to run end-to-end without paid API keys. The current code is
OpenAI-coupled (Responses API + OpenAI embeddings) and Deepgram-coupled (TTS). Every
capability should be runnable on a free stack: Groq's OpenAI-compatible endpoint for the
LLM and Whisper STT, local sentence-transformers for embeddings, edge-tts (keyless) for
TTS — with the paid providers still selectable via configuration.

## What Changes

- Replace the OpenAI Responses API call (`responses.parse`) with the universal
  `chat.completions` + JSON-schema structured output, spoken by OpenAI, Groq, Gemini's
  OpenAI-compatible endpoint, OpenRouter, and Ollama alike
- Make the LLM endpoint config-driven: `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`
  (defaults point at Groq's free tier)
- Make embeddings provider-aware: local `sentence-transformers` (all-MiniLM-L6-v2,
  keyless, offline) by default; OpenAI `text-embedding-3-small` when a key is configured
- Make STT provider-aware: OpenAI-compatible `/audio/transcriptions` (Groq's free
  whisper-large-v3 by default), Deepgram still available
- Make TTS provider-aware: `edge-tts` (keyless) by default; Deepgram when a key is set
- Update `.env.example`, README quickstart, and the Docker volume for the HF model cache

## Capabilities

### New Capabilities
- `platform/ai-providers`: the provider-agnostic configuration contract for LLM,
  embeddings, STT, and TTS

### Modified Capabilities
- `screening/resume-pipeline`: embeddings source changes (local MiniLM by default) —
  externally invisible except dimension count
- `voice/round-trip`: TTS source changes (edge-tts by default) — externally invisible

## Impact

- Backend: `core/ai.py` (parse path), `services/embeddings.py`, `services/voice.py`,
  config; new dependencies `sentence-transformers`, `edge-tts`; test fakes re-targeted to
  the chat-completions shape
- ChromaDB: existing `resume-chunks` collection has 64-dim test vectors; the volume must
  be wiped once when the dimension changes (documented migration note)
- No API surface changes; no schema changes

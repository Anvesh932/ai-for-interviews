# Tasks

## 1. Configuration and LLM boundary

- [x] 1.1 Add LLM_BASE_URL / LLM_API_KEY / LLM_MODEL, EMBEDDINGS_PROVIDER(+model), STT_MODEL, TTS_PROVIDER(+voice) to config and .env.example
- [x] 1.2 Rewrite `core/ai.py`: get_llm_client (base-url aware) + parse_structured via chat.completions JSON schema with recursive strict sanitization; verify schema sanitizer unit behavior

## 2. Embeddings and voice providers

- [x] 2.1 Rewrite `services/embeddings.py`: local sentence-transformers singleton, OpenAI when configured; verify dimension contract via tests (fakes stay)
- [x] 2.2 Rewrite `services/voice.py`: async transcribe (OpenAI-compatible endpoint) + synthesize (edge-tts default, deepgram optional); update route awaits

## 3. Tests

- [x] 3.1 Re-target fakes to chat-completions shape; update patch targets (get_llm_client); run full suite green
- [x] 3.2 Verify no-key behavior: ingestion embeds locally and persists chunks; LLM steps 503 loudly

## 4. Infra and docs

- [x] 4.1 Update Dockerfile deps, compose HF-cache volume; wipe Chroma volume (dimension migration); rebuild and smoke-test the stack
- [x] 4.2 Update README quickstart (free path) and .env.example; commit and push

# Design

## Context

The interview engine (add-interview-orchestration) accepts text answers turn by turn and
persists all state. Voice must wrap it, not fork it. See proposal.md.

## Goals / Non-Goals

**Goals:**
- Working browser round-trip: record → STT → engine → spoken question
- Deepgram behind the same typed, loud-failure boundary as OpenAI
- Zero changes to engine state semantics

**Non-Goals:**
- Live websocket streaming STT/TTS (v2 upgrade path; documented, not built)
- Voice activity detection, barge-in, echo cancellation (browser MediaRecorder basics only)
- Server-side audio validation beyond "transcription is non-empty"

## Decisions

1. **Batch STT/TTS over Deepgram REST instead of websockets for v1.** Each turn is one
   recorded utterance — batch is the accurate tool. Websocket streaming (real-time
   partials, barge-in) is the production upgrade and is called out in docs; the resume
   bullet's "real-time streaming" maps to the architecture story: the endpoint contract
   (audio in → JSON + audio out) does not change when transport does.
2. **One endpoint, one request:** `POST /interviews/{id}/voice-answer` (audio + optional
   mimetype) → transcript → `interview_service.submit_answer` → next question synthesized
   → `{turn structure..., audio}` as base64 in JSON. Single transactional round-trip keeps
   the client simple and the event trail contiguous.
3. **Deepgram REST via httpx** (`POST /v1/listen`, `POST /v1/speak?model=aura-asteroid-en`),
   behind `MissingAIKeyError` — same shape as the OpenAI boundary so failure behavior is
   uniform and testable.
4. **Voice answers reuse the guardrail path entirely** — the engine cannot tell a spoken
   answer from a typed one; tests assert flag propagation.
5. **TTS payload as base64 JSON**, not a separate audio endpoint: one response carries
   both the structured turn and the spoken question; no server-side audio caching.

## Risks / Trade-offs

- [Batch STT adds 1-3s latency per turn] → acceptable for v1; streaming is the fix
- [Base64 inflates payloads ~33%] → utterances are seconds long; fine
- [Browser mic permissions] → feature-detected recording; clear error when unavailable
- [Deepgram quota/billing] → loud 502 with provider error text, monitored as failed event

## Migration Plan

New endpoint + new optional env var. Rollback = revert commit.

## Open Questions

None.

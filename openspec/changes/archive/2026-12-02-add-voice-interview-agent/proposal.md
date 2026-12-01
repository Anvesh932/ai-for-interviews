# Proposal

## Why

Backs resume bullet 3: "Built voice-based AI interview agents (speech-to-text, real-time
streaming), shortlisting candidates concurrently; added guardrails, LLM evaluation, and
monitoring." The interview engine exists (pillar 2); this change voice-enables it so a
candidate can speak answers and hear questions.

## What Changes

- Add Deepgram integration behind the same typed config boundary: `transcribe_audio`
  (STT, pre-recorded audio) and `synthesize_speech` (TTS), each returning typed results
- Add a voice round-trip endpoint: `POST /interviews/{id}/voice-answer` accepts an audio
  file, transcribes it, feeds the transcript into the existing orchestration engine as
  the answer, and returns the JSON turn plus the next question synthesized as audio
- Add browser capture: the Interview tab gains a record button (MediaRecorder), playback
  of the synthesized question, and a transcript that already shows STT text
- Concurrency story (v1): sessions are independent HTTP requests over an async backend —
  no shared state, so parallel candidates work; Deepgram websocket streaming is the v2
  upgrade path and is documented as such
- Guardrails carry over unchanged: the engine sees the same transcript it would have
  received as text

## Capabilities

### New Capabilities
- `voice/round-trip`: audio in → transcript → engine → question audio out

### Modified Capabilities

## Impact

- Backend: `services/voice.py` (Deepgram REST via httpx), `routes/voice.py`; httpx already present
- Frontend: MediaRecorder capture + audio playback in Interview tab
- Monitoring: voice steps recorded as interview events (node names `stt`, `tts`)
- Config: new optional `DEEPGRAM_API_KEY`, same 503-on-missing behavior

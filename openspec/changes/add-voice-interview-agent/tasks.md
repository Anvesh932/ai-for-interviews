# Tasks

## 1. Deepgram boundary

- [x] 1.1 Add `services/voice.py`: typed config access, `transcribe_audio`, `synthesize_speech` via Deepgram REST, MissingAIKeyError parity with OpenAI; verify imports and 503 mapping
- [x] 1.2 Add event recording for stt/tts nodes in the voice flow

## 2. Voice round-trip endpoint

- [x] 2.1 Add `POST /interviews/{id}/voice-answer` wiring STT → engine → TTS; verify with curl-style tests using faked Deepgram HTTP
- [x] 2.2 Verify guards: 503 without key, 422 empty transcription, 409 non-awaiting interview; guardrail parity (injection via voice)

## 3. Frontend

- [x] 3.1 Add MediaRecorder capture, submit as voice answer, play returned question audio; verify `npm run build`

## 4. Documentation and close-out

- [x] 4.1 Update docs/resume-bullets.md (bullet 3 code map, streaming v2 story) and architecture.md; commit and push

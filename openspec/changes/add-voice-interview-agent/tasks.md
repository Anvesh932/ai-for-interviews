# Tasks

## 1. Deepgram boundary

- [ ] 1.1 Add `services/voice.py`: typed config access, `transcribe_audio`, `synthesize_speech` via Deepgram REST, MissingAIKeyError parity with OpenAI; verify imports and 503 mapping
- [ ] 1.2 Add event recording for stt/tts nodes in the voice flow

## 2. Voice round-trip endpoint

- [ ] 2.1 Add `POST /interviews/{id}/voice-answer` wiring STT → engine → TTS; verify with curl-style tests using faked Deepgram HTTP
- [ ] 2.2 Verify guards: 503 without key, 422 empty transcription, 409 non-awaiting interview; guardrail parity (injection via voice)

## 3. Frontend

- [ ] 3.1 Add MediaRecorder capture, submit as voice answer, play returned question audio; verify `npm run build`

## 4. Documentation and close-out

- [ ] 4.1 Update docs/resume-bullets.md (bullet 3 code map, streaming v2 story) and architecture.md; commit and push

# voice/round-trip Specification

## Purpose
The voice round-trip lets a candidate answer an interview question by speaking and hear
the next question spoken back, reusing the orchestration engine unchanged. This spec
covers the externally observable behavior of that pipeline.

## Requirements

### Requirement: Spoken answers become engine answers
A voice answer SHALL be transcribed with the configured speech-to-text provider and the
transcript SHALL be submitted to the interview engine exactly as if typed; the response
contains the same turn/evaluation/report structure as the text endpoint.

#### Scenario: Voice answer advances the interview
- **WHEN** a valid audio file is posted to the voice-answer endpoint of an
  `awaiting_answer` interview
- **THEN** the response contains the new turn whose answer equals the transcript, and
  the engine state advances (next question or report)

### Requirement: Questions are spoken back
The response SHALL include the next question (or report summary) synthesized as an
audio payload playable by a browser, alongside the JSON turn structure.

#### Scenario: Next question arrives as audio
- **WHEN** a voice answer is submitted successfully
- **THEN** the response contains an audio field decodable as a common audio format

### Requirement: Voice steps are monitored
Transcription and synthesis SHALL each record an interview event (node names `stt`
and `tts`) with input/output sizes, latency, and outcome.

#### Scenario: STT and TTS events appear
- **WHEN** a voice round-trip completes
- **THEN** the events endpoint lists both `stt` and `tts` entries for that interview

### Requirement: Missing or failed provider behaves loudly
Without a configured speech API key the voice endpoint SHALL return HTTP 503 naming the
missing variable; an empty/transcription-failing audio SHALL return HTTP 422.

#### Scenario: No key configured
- **WHEN** the voice endpoint is called without DEEPGRAM_API_KEY set
- **THEN** the response is HTTP 503 and no turn is recorded

### Requirement: Engine guardrails apply to voice answers
Voice-derived transcripts SHALL pass through the same guardrails as typed answers
(length cap, injection flagging, off-topic streak); nothing about the voice path
bypasses them.

#### Scenario: Injection attempt via voice is flagged
- **WHEN** a spoken answer transcribes to text containing an injection pattern
- **THEN** the turn's evaluation carries the injection flag exactly as in the text path

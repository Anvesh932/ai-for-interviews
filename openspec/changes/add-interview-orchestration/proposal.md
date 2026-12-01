# Proposal

## Why

Backs resume bullet 2: "Enhanced a multi-agent interview orchestration system, reducing
manual screening effort by 40%." After scoring (bullet 1), shortlisted applications need
an automated, structured interview with monitoring — this change adds it as the second
pillar, on top of the same application data.

## What Changes

- Add an interview engine driven by a LangGraph state machine with four LLM nodes:
  plan-topics, ask-question, evaluate-answer, generate-report; a conditional edge decides
  continue vs conclude (topic progress, turn budget, off-topic streak)
- Add persistence so the graph is resumable across HTTP requests: `interviews`,
  `interview_turns`, `interview_reports` tables; state is checkpointed to MySQL between
  turns (interviews are long-running; no in-memory graph state)
- Add API: start an interview for a scored application, submit answers turn by turn,
  read transcript and state, final report on conclusion
- Add guardrails: answer length cap, off-topic detection with early conclusion after
  three consecutive off-topic answers, prompt-injection flagging, hard turn budget
- Add monitoring: every LLM interaction (node, prompt size, latency, outcome) is recorded
  in `interview_events` for observability
- Add a frontend Interview page: start, converse, watch the report appear

## Capabilities

### New Capabilities
- `interview/engine`: the orchestration graph, turn flow, and persistence contract
- `interview/guardrails`: input/output safety behavior
- `interview/monitoring`: event recording for every graph step

### Modified Capabilities

## Impact

- Backend: new models, `services/interview_graph.py` + `services/interview_service.py`, one new router; langgraph already in requirements
- MySQL: three new tables; ChromaDB reused for resume evidence when planning topics
- Frontend: one new tab; reuses the api client module
- Scoring (bullet 1) is untouched; interviews reference applications, not scores

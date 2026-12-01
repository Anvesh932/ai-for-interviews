# Tasks

## 1. Persistence layer

- [ ] 1.1 Add models (Interview, InterviewTurn, InterviewReport, InterviewEvent), schemas, and verify tables created on startup
- [ ] 1.2 Add state serialization helpers (graph state ↔ JSON) with unit checks

## 2. Orchestration graph

- [ ] 2.1 Implement `services/interview_graph.py`: StateGraph with plan/ask/evaluate/report nodes and the conditional continue-vs-conclude edge
- [ ] 2.2 Implement `services/interview_service.py`: start (plan + first ask), submit answer (evaluate + advance), conclude, all checkpointing to MySQL; verify full flow via tests with scripted fakes

## 3. API surface

- [ ] 3.1 Add routes: POST /applications/{id}/interviews, POST /interviews/{id}/answer, GET /interviews/{id}, GET /interviews/{id}/events; verify with curl (guards: 404s, 409 on concluded/unscored-ready states)

## 4. Guardrails and monitoring

- [ ] 4.1 Length cap, empty-answer rejection, off-topic streak (3 → early conclude), injection flagging; verify each with tests
- [ ] 4.2 Event recording in every LLM node with sizes and latency; verify events endpoint

## 5. Frontend

- [ ] 5.1 Add Interview tab: start per application, transcript view, answer box, report panel; verify `npm run build` and a scripted browser walkthrough

## 6. Documentation and close-out

- [ ] 6.1 Update docs/resume-bullets.md (bullet 2 code map) and architecture.md; commit and push

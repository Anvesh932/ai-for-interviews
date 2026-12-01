# Design

## Context

Screening pillar (add-resume-scoring) is live: applications carry extracted resume text
and ChromaDB evidence. Interviews must be long-running, HTTP-friendly, and observable.
See proposal.md.

## Goals / Non-Goals

**Goals:**
- A real LangGraph state machine (nodes + conditional edges), not a hand-rolled loop
- State survives process restarts between turns
- Guardrails and monitoring as first-class, spec'd behavior
- Fully testable with scripted fakes

**Non-Goals:**
- Real-time streaming/WebSockets (that is the voice pillar's job, wrapping this engine)
- Multi-candidate concurrent scheduling UI (engine supports it; UI is one-at-a-time)
- Automatic rescheduling/retries of failed LLM calls beyond a single clear error

## Decisions

1. **LangGraph StateGraph with manual DB checkpointing.** The graph defines the step
   order (plan → ask → [answer] → evaluate → decide → ask → … → report); each HTTP
   request advances one step and persists the resulting state to MySQL. Alternative
   considered: LangGraph's MemorySaver checkpointer — in-memory, lost on restart, and
   threads don't map cleanly to a stateless API. Manual checkpointing is 30 lines and
   every interviewer can follow it. The state is serialized as JSON on the `interviews`
   row (`graph_state_json`).
2. **Topic-per-turn structure.** The planner produces 3-5 topics once; each topic gets
   exactly one question. Deterministic structure makes evaluation and comparison fair —
   and is itself an interview talking point (structured interviews outperform free-form).
3. **Evaluator decides progress.** The conditional edge reads the evaluation (score,
   off_topic flag) and turn budget from state — NOT extra LLM calls. One LLM call per
   turn keeps cost and latency predictable.
4. **Guardrails layered in code, not prompt-only:** length cap (422 before any LLM),
   off-topic streak counter in state, injection regex flags, hard turn budget. The LLM
   evaluation adds a semantic off-topic judgment on top.
5. **Monitoring via a small `record_event` helper** called in each LLM node — explicit,
   readable, no middleware magic. `interview_events` rows carry sizes and latency, never
   raw prompts (keeps the table safe to expose).
6. **Evidence for planning:** the planner receives the JD plus the top resume chunks
   (retrieved with the JD embedding) so topics target the candidate's claimed experience
   and the job's real requirements — gaps become interview topics.

## Risks / Trade-offs

- [State drift between DB and graph] → single writer: the service reconstructs state
  from the DB row, runs one node, writes back; no parallel writes to one interview
- [LLM latency per turn (~2-4s)] → acceptable for turn-based chat; streaming arrives
  with the voice pillar
- [Injection regex evasion] → regex is a triage signal, not the only defense; the
  evaluator's off-topic flag and structured outputs bound the damage

## Migration Plan

New tables only; created on startup. Rollback = revert commit.

## Open Questions

None.

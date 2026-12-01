# interview/monitoring Specification

## Purpose
Monitoring makes every LLM interaction observable: what ran, how long it took, and
whether it succeeded. This is the audit trail for interviews.

## Requirements

### Requirement: Every LLM node records an event
Each graph node that calls the LLM SHALL record an event row with the node name, the
interview id, input/output size in characters, latency in milliseconds, and outcome
(ok or error).

#### Scenario: Events accumulate across a full interview
- **WHEN** an interview runs from start to report
- **THEN** the events endpoint for that interview shows at least one event per LLM node
  execution, in chronological order

### Requirement: Events are queryable per interview
The API SHALL expose the event list for a given interview, newest last.

#### Scenario: Read events
- **WHEN** the events endpoint is queried for a running interview
- **THEN** it returns the recorded events without exposing raw prompts (sizes only)

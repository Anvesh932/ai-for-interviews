# interview/engine Specification

## Purpose
The interview engine runs a structured, LLM-conducted interview per application: it
plans topics from the job description and resume evidence, asks one question per topic,
evaluates each answer, and produces a final report. The graph is resumable: state lives
in MySQL between HTTP turns, not in memory.

## Requirements

### Requirement: Interview topics are planned from job and resume
Starting an interview SHALL produce 3-5 topics derived from the job description and the
candidate's own resume evidence, stored on the interview record, and SHALL ask the first
question immediately.

#### Scenario: Start returns first question
- **WHEN** an interview is started for an application with a resume
- **THEN** the response contains the planned topics and the first question, and the
  interview status is `awaiting_answer`

### Requirement: One question per topic, evaluated turn by turn
Each submitted answer SHALL be evaluated (0-10 score, feedback, flags) and persisted as
a turn; the engine then either asks the next topic's question or concludes.

#### Scenario: Answer advances the interview
- **WHEN** an answer is submitted to an `awaiting_answer` interview
- **THEN** the response contains the evaluation of that answer and the next question (or
  the final report if the interview concluded), and the turn is recorded in order

### Requirement: Conclusion produces a persisted report
On conclusion the engine SHALL generate and persist a report: overall 0-100, summary,
strengths, gaps, recommendation, and the model used; the interview status becomes
`concluded`.

#### Scenario: Report available after conclusion
- **WHEN** all topics are exhausted (or the early-conclusion guardrail fires)
- **THEN** the final response contains the report and subsequent answer submissions are
  rejected with HTTP 409

### Requirement: Interviews are resumable across requests
The engine state (current topic, turn count, off-topic streak) SHALL be reconstructed
from the database on every request, so a server restart between turns loses nothing.

#### Scenario: Restart between turns is invisible
- **WHEN** the backend process restarts between an answer submission and the next one
- **THEN** the next turn continues from the recorded topic and turn count

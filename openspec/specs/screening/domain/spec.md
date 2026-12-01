# screening/domain Specification

## Purpose
The screening domain defines the entities behind hiring: candidates, job openings, and
applications linking the two, plus scores attached to applications. This spec covers the
data model and its read/write surface, not the AI pipeline.

## Requirements

### Requirement: Job creation
The system SHALL allow creating a job with a title and a job-description text, and
SHOULD list jobs newest first with their id, title, and creation time.

#### Scenario: Create and list a job
- **WHEN** a client posts `{"title": "ML Engineer", "description": "..."}` to the jobs endpoint
- **THEN** the response contains the created job with an id, and a subsequent list includes it

### Requirement: Candidate creation
The system SHALL allow creating a candidate with a name and optional email/phone,
rejecting duplicate emails when an email is provided.

#### Scenario: Duplicate email rejected
- **WHEN** two candidates are created with the same non-empty email
- **THEN** the second creation fails with HTTP 409

### Requirement: Application links candidate, job, and resume
The system SHALL allow an application to reference exactly one candidate and one job,
and SHALL store the uploaded resume file name and the extracted full text.

#### Scenario: Application requires existing entities
- **WHEN** an application is posted referencing a candidate id or job id that does not exist
- **THEN** the request fails with HTTP 404 and does not create a partial record

### Requirement: Scores belong to applications
Every stored score SHALL reference exactly one application and record the overall score,
per-criterion scores, strengths, gaps, recommendation, and the model used.

#### Scenario: Score history is queryable
- **WHEN** an application has been scored twice
- **THEN** the scores endpoint for that application returns both records in creation order

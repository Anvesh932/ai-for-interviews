# screening/scoring Specification

## Purpose
Scoring compares an application's resume against a job's description using retrieval and
an LLM rubric, producing a persisted, auditable evaluation. This spec covers the scoring
behavior only; ingestion and retrieval internals live in the resume-pipeline spec.

## Requirements

### Requirement: Scoring is retrieval-augmented and evidence-based
Scoring SHALL retrieve the resume chunks most relevant to the job description before
asking the LLM, and the LLM prompt SHALL include only retrieved evidence plus the job
description; the response SHALL be a rubric score (0-100 overall, per-criterion 0-100,
strengths, gaps, recommendation) persisted with the model name.

#### Scenario: Scoring a strong match
- **WHEN** a resume closely matching the job description is scored
- **THEN** the stored overall score is at least the per-criterion average rounded, and
  the recommendation is one of the defined enum values (strong_match, match, weak_match, no_match)

### Requirement: Scoring requires prior ingestion and job description
Scoring SHALL fail with HTTP 409 if the application has no extracted resume text, and
SHALL fail with HTTP 422 if the application's job has no description to score against.

#### Scenario: Score before upload is rejected
- **WHEN** scoring is requested for an application without extracted text
- **THEN** the response is HTTP 409 and no score is stored

### Requirement: Scores are idempotent to re-runs
Re-scoring the same application SHALL create a new score record (history preserved),
each record carrying its own timestamp and model name.

#### Scenario: Re-score keeps history
- **WHEN** the same application is scored twice
- **THEN** two score records exist and the scores endpoint returns both in creation order

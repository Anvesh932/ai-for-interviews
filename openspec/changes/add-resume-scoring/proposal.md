# Proposal

## Why

Backs resume bullet 1: "Engineered an end-to-end AI resume scoring and parsing system
using LLMs, embeddings, and RAG, automating candidate evaluation across job roles." The
skeleton has no domain features; this is the first pillar.

## What Changes

- Add the relational core: `candidates`, `jobs`, `applications`, `resume_scores` tables (SQLAlchemy 2.x, async)
- Add resume ingestion: `POST /api/applications` accepts a PDF/TXT resume, extracts text (pypdf), parses it into structured JSON via OpenAI (name, contact, skills, experience, education)
- Add the RAG pipeline: resume text is chunked, embedded (text-embedding-3-small), and stored in a ChromaDB collection with application metadata
- Add scoring: `POST /api/applications/{id}/score` retrieves the resume chunks most relevant to the job description, then asks the LLM for an evidence-based score (rubric: skills match, experience relevance, education) persisted as a `resume_score`
- Add read endpoints for jobs, candidates, applications, and scores
- Add a frontend "Screening" page: create job, create candidate, upload resume, trigger score, view results
- AI clients are optional-by-config: missing keys return explicit 503s naming the missing variable

## Capabilities

### New Capabilities
- `screening/domain`: the candidate/job/application data model and CRUD read surface
- `screening/resume-pipeline`: resume text extraction, LLM structured parsing, chunk + embedding storage
- `screening/scoring`: retrieval-augmented, rubric-based scoring persisted per application

### Modified Capabilities

## Impact

- Backend: new models, three new routers, three new services (parser, vector store, scorer); pypdf dependency added
- ChromaDB: one new collection `resume-chunks` (created lazily)
- Frontend: one new page plus an api client module
- MySQL: schema created on startup (Base.metadata.create_all equivalent, async)

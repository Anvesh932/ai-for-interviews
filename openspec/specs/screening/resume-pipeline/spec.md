# screening/resume-pipeline Specification

## Purpose
The resume pipeline turns an uploaded resume into (a) structured JSON the rest of the
system can reason about and (b) embedded chunks in the vector store for retrieval. This
spec defines the externally observable behavior of that transformation.

## Requirements

### Requirement: Text extraction from resumes
Uploading an application SHALL accept PDF and plain-text resumes and SHALL extract the
full text; an empty or unreadable file SHALL be rejected with HTTP 422.

#### Scenario: PDF resume uploaded
- **WHEN** a valid one-page PDF resume is uploaded
- **THEN** the stored application has extracted text containing the resume's visible content

#### Scenario: Empty file rejected
- **WHEN** an upload contains an empty file or a file yielding no extractable text
- **THEN** the response is HTTP 422 with a message naming the problem

### Requirement: LLM structured parsing
The pipeline SHALL parse extracted resume text into structured JSON (name, email, phone,
skills, experience entries with title/company/summary, education entries) using the
configured LLM, and the parsed JSON SHALL be stored on the application.

#### Scenario: Successful parse
- **WHEN** a resume with a known name and skills is uploaded and the LLM is available
- **THEN** the stored parsed JSON contains that name and those skills

#### Scenario: LLM unavailable fails loudly
- **WHEN** the OpenAI API key is not configured and a resume upload requiring parsing arrives
- **THEN** the response is HTTP 503 naming the missing configuration variable

### Requirement: Resume chunks are embedded and retrievable
The pipeline SHALL split extracted resume text into overlapping chunks, embed them with
the configured embedding model, and store them in the vector store with metadata binding
each chunk to its application; chunking and storage details are internal.

#### Scenario: Chunks retrievable per application
- **WHEN** a resume has been ingested
- **THEN** a vector-store query filtered to that application returns at least one chunk
  whose document text is part of the resume

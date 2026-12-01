# platform/bootstrap Specification

## Purpose
The bootstrap capability defines the platform skeleton that every later feature builds on:
service composition (MySQL, ChromaDB, backend, frontend), runtime configuration, and the
health/readiness contract that proves the whole stack is up and mutually reachable.

## Requirements

### Requirement: Single-command startup
Running `docker compose up` SHALL start MySQL, ChromaDB, the FastAPI backend, and the
frontend dev server without any additional manual steps beyond providing a `.env` file.

#### Scenario: Cold start with configured .env
- **WHEN** a developer runs `docker compose up` with a valid `.env` and no volumes exist yet
- **THEN** all four services reach a running state and the backend connects to MySQL and ChromaDB

### Requirement: Backend health contract
The backend SHALL expose `GET /health` returning `{"status": "ok"}` with HTTP 200, requiring
no database or external service access, and SHALL expose `GET /ready` reporting MySQL and
ChromaDB connectivity.

#### Scenario: Backend reachable
- **WHEN** the backend container is running
- **THEN** `GET /health` returns HTTP 200 with status ok, and `GET /ready` reports the state
  of each dependency (mysql: up/down, chroma: up/down)

### Requirement: Frontend-backend reachability
The frontend SHALL load at its dev URL and successfully fetch the backend health endpoint
through the configured backend base URL, displaying the backend status to the user.

#### Scenario: Frontend shows backend status
- **WHEN** a user opens the frontend at http://localhost:3000 with the backend running
- **THEN** the UI displays the backend health status fetched from the backend API

### Requirement: Configuration via environment
All service addresses, credentials, and API keys SHALL come from environment variables
with `.env` as the source and `.env.example` documenting every variable; the app SHALL NOT
start with silently-missing required keys for enabled features.

#### Scenario: Missing OpenAI key fails loudly only when AI features are used
- **WHEN** the backend starts without an OpenAI API key
- **THEN** health endpoints still work, but any AI-feature request returns an explicit
  configuration error identifying the missing key

### Requirement: Secrets excluded from version control
The repository SHALL contain no real credentials; `.env` SHALL be gitignored and only
`.env.example` with placeholder values SHALL be committed.

#### Scenario: No secrets in repository
- **WHEN** the repository is inspected (any commit)
- **THEN** no real API keys or passwords appear, and `.env` is not tracked by git

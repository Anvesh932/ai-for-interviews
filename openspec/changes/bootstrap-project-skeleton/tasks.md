# Tasks

## 1. Repository hygiene

- [x] 1.1 Add `.gitignore`, `.gitattributes`, MIT `LICENSE`, `.env.example`, root `README.md` skeleton
- [x] 1.2 Verify: `git status` shows no unwanted files; `.env` ignored

## 2. Docker orchestration

- [x] 2.1 Write `docker-compose.yml` for mysql, chroma, backend, frontend (volumes, env, ports, healthchecks)
- [x] 2.2 Verify: `docker compose config` validates without errors

## 3. Backend skeleton

- [x] 3.1 Create `backend/` layout: `requirements.txt`, `Dockerfile`, `app/` package with `main.py`, `core/config.py`, `db/session.py`
- [x] 3.2 Implement `GET /health` and `GET /ready` (MySQL + Chroma connectivity checks)
- [x] 3.3 Verify: start uvicorn locally against Dockerized MySQL/Chroma; both endpoints return expected JSON

## 4. Frontend skeleton

- [x] 4.1 Scaffold Vite + React + TS app in `frontend/` with backend status fetch on the home page
- [x] 4.2 Verify: `npm run build` passes; dev server renders backend status

## 5. Documentation seed

- [x] 5.1 Write `docs/architecture.md` (service diagram, port map, decision table, how-to-run)
- [x] 5.2 Verify: README instructions match actual commands; architecture doc reviewed against the built layout

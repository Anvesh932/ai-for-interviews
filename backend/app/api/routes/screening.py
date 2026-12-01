"""Screening API: jobs, candidates, applications, scores."""

import json

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.ai import MissingAIKeyError
from app.core.config import get_settings
from app.db.session import get_db
from app.models.models import Application, Candidate, Job, ResumeScore
from app.schemas.schemas import (
    ApplicationRead,
    CandidateCreate,
    CandidateRead,
    JobCreate,
    JobRead,
    ParsedResume,
    ScoreRead,
)
from app.services import scoring, vector_store
from app.services.embeddings import embed_texts
from app.services.resume_parser import extract_text, parse_resume

router = APIRouter(tags=["screening"])


# --- jobs --------------------------------------------------------------------


@router.post("/jobs", response_model=JobRead, status_code=201)
async def create_job(payload: JobCreate, db: AsyncSession = Depends(get_db)) -> Job:
    job = Job(title=payload.title, description=payload.description)
    db.add(job)
    await db.commit()
    await db.refresh(job)
    return job


@router.get("/jobs", response_model=list[JobRead])
async def list_jobs(db: AsyncSession = Depends(get_db)) -> list[Job]:
    result = await db.execute(select(Job).order_by(Job.id.desc()))
    return list(result.scalars())


# --- candidates --------------------------------------------------------------


@router.post("/candidates", response_model=CandidateRead, status_code=201)
async def create_candidate(payload: CandidateCreate, db: AsyncSession = Depends(get_db)) -> Candidate:
    if payload.email:
        existing = await db.execute(select(Candidate).where(Candidate.email == payload.email))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=409, detail=f"candidate with email {payload.email} already exists")
    candidate = Candidate(name=payload.name, email=payload.email, phone=payload.phone)
    db.add(candidate)
    await db.commit()
    await db.refresh(candidate)
    return candidate


@router.get("/candidates", response_model=list[CandidateRead])
async def list_candidates(db: AsyncSession = Depends(get_db)) -> list[Candidate]:
    result = await db.execute(select(Candidate).order_by(Candidate.id.desc()))
    return list(result.scalars())


# --- applications ------------------------------------------------------------


async def _get_application_or_404(application_id: int, db: AsyncSession) -> Application:
    application = await db.get(Application, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="application not found")
    return application


async def _create_application(
    candidate_id: int, job_id: int, filename: str | None, data: bytes | None, db: AsyncSession
) -> ApplicationRead:
    if await db.get(Candidate, candidate_id) is None:
        raise HTTPException(status_code=404, detail="candidate not found")
    job = await db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="job not found")

    resume_text = None
    if data is not None:
        try:
            resume_text = extract_text(filename or "resume.txt", data)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    application = Application(
        candidate_id=candidate_id, job_id=job_id, resume_filename=filename, resume_text=resume_text
    )
    db.add(application)
    await db.commit()
    await db.refresh(application)

    # Ingestion: parse with the LLM (structured), then chunk + embed + store.
    if resume_text:
        try:
            parsed = parse_resume(resume_text)
            application.parsed_json = json.dumps(parsed.model_dump(), ensure_ascii=False)
            application.parsed_at = application.created_at
        except MissingAIKeyError:
            # Application row (with extracted text) is kept; the parsed profile
            # is absent and scoring will 503 until a key is configured.
            pass
        # Embeddings are keyless by default, so evidence is stored even when
        # the LLM is unavailable — retrieval readiness never depends on a key.
        try:
            vector_store.ingest_resume_chunks(application.id, resume_text, embed_texts)
            await db.commit()
        except MissingAIKeyError:
            # Only reachable with EMBEDDINGS_PROVIDER=openai and no key.
            pass
    await db.refresh(application)
    return _to_application_read(application)


@router.post("/applications", response_model=ApplicationRead, status_code=201)
async def create_application_with_resume(
    candidate_id: int = Form(...),
    job_id: int = Form(...),
    resume: UploadFile | None = File(None),
    db: AsyncSession = Depends(get_db),
) -> ApplicationRead:
    data = await resume.read() if resume is not None else None
    return await _create_application(candidate_id, job_id, resume.filename if resume else None, data, db)


@router.get("/applications", response_model=list[ApplicationRead])
async def list_applications(db: AsyncSession = Depends(get_db)) -> list[Application]:
    result = await db.execute(select(Application).order_by(Application.id.desc()))
    return [_to_application_read(a) for a in result.scalars()]


@router.get("/applications/{application_id}", response_model=ApplicationRead)
async def get_application(application_id: int, db: AsyncSession = Depends(get_db)) -> ApplicationRead:
    return _to_application_read(await _get_application_or_404(application_id, db))


@router.get("/applications/{application_id}/scores", response_model=list[ScoreRead])
async def list_scores(application_id: int, db: AsyncSession = Depends(get_db)) -> list[ScoreRead]:
    await _get_application_or_404(application_id, db)
    result = await db.execute(
        select(ResumeScore).where(ResumeScore.application_id == application_id).order_by(ResumeScore.run_number)
    )
    scores = []
    for score in result.scalars():
        scores.append(
            ScoreRead(
                id=score.id,
                application_id=score.application_id,
                run_number=score.run_number,
                overall_score=score.overall_score,
                criteria=json.loads(score.criteria_json),
                strengths=json.loads(score.strengths_json),
                gaps=json.loads(score.gaps_json),
                recommendation=score.recommendation,
                model_used=score.model_used,
                created_at=score.created_at,
            )
        )
    return scores


def _to_application_read(application: Application) -> ApplicationRead:
    parsed = None
    if application.parsed_json:
        parsed = ParsedResume.model_validate_json(application.parsed_json)
    return ApplicationRead(
        id=application.id,
        candidate_id=application.candidate_id,
        job_id=application.job_id,
        resume_filename=application.resume_filename,
        resume_text=application.resume_text,
        parsed=parsed,
        parsed_at=application.parsed_at,
        created_at=application.created_at,
    )


# --- scores ------------------------------------------------------------------


@router.post("/applications/{application_id}/score", response_model=ScoreRead, status_code=201)
async def score_application(application_id: int, db: AsyncSession = Depends(get_db)) -> ScoreRead:
    application = await _get_application_or_404(application_id, db)
    if not application.resume_text:
        raise HTTPException(status_code=409, detail="application has no resume text; upload a resume first")
    job = await db.get(Job, application.job_id)
    if job is None or not job.description:
        raise HTTPException(status_code=422, detail="job has no description to score against")

    try:
        recommendation = scoring.score_application(
            application.resume_text, job.description, application.id, embed_texts
        )
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except MissingAIKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    # Append-only history: each run gets the next run_number.
    max_run = await db.execute(
        select(func.max(ResumeScore.run_number)).where(ResumeScore.application_id == application_id)
    )
    run_number = (max_run.scalar() or 0) + 1
    score = ResumeScore(
        application_id=application_id,
        run_number=run_number,
        overall_score=recommendation.overall_score,
        criteria_json=json.dumps(recommendation.criteria.model_dump()),
        strengths_json=json.dumps(recommendation.strengths),
        gaps_json=json.dumps(recommendation.gaps),
        recommendation=recommendation.recommendation,
        model_used=get_settings().llm_model,
    )
    db.add(score)
    await db.commit()
    await db.refresh(score)
    return ScoreRead(
        id=score.id,
        application_id=score.application_id,
        run_number=score.run_number,
        overall_score=score.overall_score,
        criteria=recommendation.criteria,
        strengths=recommendation.strengths,
        gaps=recommendation.gaps,
        recommendation=score.recommendation,
        model_used=score.model_used,
        created_at=score.created_at,
    )

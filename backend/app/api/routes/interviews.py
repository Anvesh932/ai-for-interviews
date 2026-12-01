"""Interview API: start, answer, inspect, monitor."""

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.ai import AIUnavailableError, MissingAIKeyError
from app.db.session import get_db
from app.models.models import Interview, InterviewEvent, InterviewReport, InterviewTurn
from app.schemas.schemas import (
    AnswerSubmit,
    EventRead,
    InterviewStart,
    ReportRead,
    TurnRead,
)
from app.services import interview_service
from app.services.interview_service import InterviewFlowError

router = APIRouter(tags=["interviews"])


def _interview_start(interview: Interview) -> InterviewStart:
    topics = json.loads(interview.topics_json)
    turn = interview.turns[0] if interview.turns else None
    return InterviewStart(
        id=interview.id,
        application_id=interview.application_id,
        status=interview.status,
        topics=topics,
        question=turn.question if turn is not None else "",
        turn_number=turn.turn_number if turn is not None else 0,
    )


@router.post("/applications/{application_id}/interviews", response_model=InterviewStart, status_code=201)
async def start_interview(application_id: int, db: AsyncSession = Depends(get_db)) -> InterviewStart:
    try:
        interview = await interview_service.start_interview(application_id, db)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InterviewFlowError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except MissingAIKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIUnavailableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return _interview_start(interview)


@router.post("/interviews/{interview_id}/answer")
async def submit_answer(interview_id: int, payload: AnswerSubmit, db: AsyncSession = Depends(get_db)) -> dict:
    try:
        interview = await interview_service.submit_answer(interview_id, payload.answer, db)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InterviewFlowError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except MissingAIKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except AIUnavailableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return await _interview_snapshot(interview, db)


@router.get("/interviews/{interview_id}")
async def get_interview(interview_id: int, db: AsyncSession = Depends(get_db)) -> dict:
    interview = await db.get(Interview, interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail="interview not found")
    return await _interview_snapshot(interview, db)


async def _interview_snapshot(interview: Interview, db: AsyncSession) -> dict:
    # Re-fetch with eager loading: lazy loads would need implicit sync IO,
    # which asyncmy sessions forbid (MissingGreenlet).
    interview = (
        await db.execute(
            select(Interview)
            .options(selectinload(Interview.turns), selectinload(Interview.report))
            .where(Interview.id == interview.id)
        )
    ).scalar_one()
    topics = json.loads(interview.topics_json)
    report = interview.report
    return {
        "id": interview.id,
        "application_id": interview.application_id,
        "status": interview.status,
        "topics": topics,
        "turns": [
            TurnRead(
                turn_number=t.turn_number,
                topic=t.topic,
                question=t.question,
                answer=t.answer,
                evaluation=json.loads(t.evaluation_json) if t.evaluation_json else None,
                asked_at=t.asked_at,
                answered_at=t.answered_at,
            )
            for t in interview.turns
        ],
        "report": (
            ReportRead(
                overall_score=report.overall_score,
                summary=report.summary,
                strengths=json.loads(report.strengths_json),
                gaps=json.loads(report.gaps_json),
                recommendation=report.recommendation,
                model_used=report.model_used,
                created_at=report.created_at,
            ).model_dump()
            if report is not None
            else None
        ),
    }


@router.get("/interviews/{interview_id}/events", response_model=list[EventRead])
async def list_events(interview_id: int, db: AsyncSession = Depends(get_db)) -> list[EventRead]:
    interview = await db.get(Interview, interview_id)
    if interview is None:
        raise HTTPException(status_code=404, detail="interview not found")
    result = await db.execute(
        select(InterviewEvent)
        .where(InterviewEvent.interview_id == interview_id)
        .order_by(InterviewEvent.id)
    )
    return [EventRead.model_validate(e, from_attributes=True) for e in result.scalars()]

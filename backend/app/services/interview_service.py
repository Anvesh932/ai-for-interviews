"""Interview service: the bridge between HTTP turns and the LangGraph state machine.

Checkpointing model (design decision #1 in the openspec change):
- The graph holds no long-lived state. Every HTTP request rebuilds InterviewState
  from the `interviews` row, advances one step-group through the graph, then
  serializes the state back. A process restart between turns loses nothing.
- Two compiled graphs share the same node functions, differing only in entry
  point: `start_graph` (plan → ask) runs on creation; `turn_graph`
  (evaluate → decide → ask|report) runs per submitted answer.
"""

import json

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.models import Application, Interview, InterviewEvent, InterviewReport, InterviewTurn, Job
from app.schemas.schemas import (
    AnswerEvaluation,
    FinalReport,
    InterviewQuestion,
    PlannedTopics,
)
from app.services import interview_graph as ig
from app.services import vector_store
from app.services.embeddings import embed_texts


class InterviewFlowError(RuntimeError):
    """Raised on invalid flow transitions; mapped to HTTP 409 by the router."""


def _serialize(state: ig.InterviewState) -> str:
    data = dict(state)
    data["evaluations"] = [e.model_dump() for e in state["evaluations"]]
    if state.get("report") is not None:
        data["report"] = state["report"].model_dump()
    return json.dumps(data, ensure_ascii=False, default=str)


def _deserialize(raw: str) -> ig.InterviewState:
    data = json.loads(raw)
    data["evaluations"] = [AnswerEvaluation.model_validate(e) for e in data.get("evaluations", [])]
    if data.get("report") is not None:
        data["report"] = FinalReport.model_validate(data["report"])
    return data  # type: ignore[return-value]


def _make_recorder(db: AsyncSession, interview_id: int):
    """Bind the recorder to one interview. `interview_id=None` buffers events
    (used at creation, where the row id only exists after flush); the buffered
    events are attached later via `flush_buffered_events`."""
    buffered: list[dict] = []

    def recorder(node: str, input_chars: int, output_chars: int, latency_ms: int, outcome: str) -> None:
        event = {
            "node": node,
            "input_chars": input_chars,
            "output_chars": output_chars,
            "latency_ms": latency_ms,
            "outcome": outcome,
        }
        if interview_id is None:
            buffered.append(event)
        else:
            db.add(InterviewEvent(interview_id=interview_id, **event))

    recorder.buffered = buffered  # type: ignore[attr-defined]
    return recorder


def flush_buffered_events(db: AsyncSession, interview_id: int, recorder) -> None:
    for event in recorder.buffered:  # type: ignore[attr-defined]
        db.add(InterviewEvent(interview_id=interview_id, **event))
    recorder.buffered.clear()  # type: ignore[attr-defined]


def _evidence_for(application: Application, job_description: str) -> str:
    chunks = vector_store.retrieve_evidence(job_description, application.id, embed_texts, n_results=6)
    if not chunks:  # vector store empty (e.g. ingested before key existed)
        return (application.resume_text or "")[:4000]
    return "\n---\n".join(c.document for c in chunks)


async def start_interview(application_id: int, db: AsyncSession) -> Interview:
    application = await db.get(Application, application_id)
    if application is None:
        raise KeyError("application not found")
    if not application.resume_text:
        raise InterviewFlowError("application has no resume; upload one first")
    job = await db.get(Job, application.job_id)
    if job is None or not job.description:
        raise InterviewFlowError("application's job has no description")

    existing = await db.execute(
        select(Interview).where(
            Interview.application_id == application_id, Interview.status != "concluded"
        )
    )
    if existing.scalar_one_or_none():
        raise InterviewFlowError("an active interview already exists for this application")

    recorder = _make_recorder(db, None)  # id bound after the row is flushed
    state: ig.InterviewState = {
        "job_description": job.description,
        "resume_evidence": _evidence_for(application, job.description),
        "topics": [],
        "current_topic_index": 0,
        "turn_count": 0,
        "off_topic_streak": 0,
        "evaluations": [],
        "question": "",
        "answer": "",
        "report": None,
        "status": "awaiting_answer",
        "injection_flagged": False,
    }
    compiled = ig.build_graph(recorder)
    final_state = compiled.start.invoke(dict(state), {"recursion_limit": 20})

    interview = Interview(
        application_id=application_id,
        status=final_state["status"],
        topics_json=json.dumps(final_state["topics"], ensure_ascii=False),
        graph_state_json="{}",
    )
    db.add(interview)
    await db.flush()
    db.add(
        InterviewTurn(
            interview_id=interview.id,
            turn_number=1,
            topic=final_state["topics"][0],
            question=final_state["question"],
        )
    )
    flush_buffered_events(db, interview.id, recorder)
    interview.graph_state_json = _serialize(final_state)
    await db.commit()
    return (
        await db.execute(
            select(Interview).options(selectinload(Interview.turns)).where(Interview.id == interview.id)
        )
    ).scalar_one()


async def submit_answer(interview_id: int, answer: str, db: AsyncSession) -> Interview:
    interview = await db.get(Interview, interview_id)
    if interview is None:
        raise KeyError("interview not found")
    if interview.status != "awaiting_answer":
        raise InterviewFlowError(f"interview is {interview.status}; cannot accept answers")

    state = _deserialize(interview.graph_state_json)
    state["answer"] = answer
    state["injection_flagged"] = ig.contains_injection(answer)

    recorder = _make_recorder(db, interview.id)
    turn = (
        await db.execute(
            select(InterviewTurn)
            .where(InterviewTurn.interview_id == interview.id)
            .order_by(InterviewTurn.turn_number.desc())
        )
    ).scalars().first()
    if turn is None:
        raise InterviewFlowError("interview has no open turn")

    compiled = ig.build_graph(recorder)
    final_state = compiled.turn.invoke(dict(state), {"recursion_limit": 20})

    # Close the answered turn.
    last_evaluation = final_state["evaluations"][-1]
    turn.answer = answer
    turn.answered_at = turn.answered_at or turn.asked_at
    turn.evaluation_json = json.dumps(last_evaluation.model_dump(), ensure_ascii=False)

    if final_state["status"] == "concluded":
        interview.status = "concluded"
        report = final_state["report"]
        if report is not None:
            db.add(
                InterviewReport(
                    interview_id=interview.id,
                    overall_score=report.overall_score,
                    summary=report.summary,
                    strengths_json=json.dumps(report.strengths, ensure_ascii=False),
                    gaps_json=json.dumps(report.gaps, ensure_ascii=False),
                    recommendation=report.recommendation,
                    model_used="",
                )
            )
            interview.concluded_at = turn.answered_at
    else:
        # The graph asked the next question: open a new turn.
        new_turn_number = (turn.turn_number or 0) + 1
        db.add(
            InterviewTurn(
                interview_id=interview.id,
                turn_number=new_turn_number,
                topic=final_state["topics"][final_state["current_topic_index"]],
                question=final_state["question"],
            )
        )

    interview.graph_state_json = _serialize(final_state)
    await db.commit()
    return (
        await db.execute(
            select(Interview).options(selectinload(Interview.turns)).where(Interview.id == interview.id)
        )
    ).scalar_one()

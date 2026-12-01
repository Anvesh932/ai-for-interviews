"""Voice round-trip: audio in → transcript → engine → question audio out.

The engine cannot tell a spoken answer from a typed one: transcription output
flows through interview_service.submit_answer, so every guardrail (length cap,
injection flagging, off-topic streak) applies identically. stt/tts steps are
recorded as interview events for monitoring.
"""

import time

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.ai import AIUnavailableError, MissingAIKeyError
from app.db.session import get_db
from app.services import interview_service, voice
from app.services.interview_service import InterviewFlowError
from app.services.voice import MissingSpeechKeyError, VoiceProviderError

router = APIRouter(tags=["voice"])


@router.post("/interviews/{interview_id}/voice-answer")
async def voice_answer(
    interview_id: int,
    audio: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> dict:
    data = await audio.read()
    started = time.perf_counter()

    try:
        transcript = await voice.transcribe_audio(data, audio.content_type or "audio/webm")
        db.add(_event(db, interview_id, "stt", len(data), len(transcript.text), started, "ok"))
    except MissingSpeechKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except VoiceProviderError as exc:
        raise HTTPException(status_code=422 if "no text" in str(exc) else 502, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001 — event must be recorded before surfacing
        db.add(_event(db, interview_id, "stt", len(data), 0, started, "error"))
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    try:
        interview = await interview_service.submit_answer(interview_id, transcript.text, db)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InterviewFlowError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except (MissingAIKeyError, AIUnavailableError) as exc:
        raise HTTPException(status_code=503 if isinstance(exc, MissingAIKeyError) else 502, detail=str(exc)) from exc

    # Speak the next question, or the report summary when concluded.
    last_turn = interview.turns[-1] if interview.turns else None
    spoken = last_turn.question if interview.status == "awaiting_answer" and last_turn else "The interview has concluded."
    started_tts = time.perf_counter()
    try:
        speech = await voice.synthesize_speech(spoken)
        db.add(_event(db, interview_id, "tts", len(spoken), len(speech.audio_base64), started_tts, "ok"))
        await db.commit()
    except MissingSpeechKeyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except VoiceProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    from app.api.routes.interviews import _interview_snapshot

    snapshot = await _interview_snapshot(interview, db)
    return {**snapshot, "transcript": transcript.model_dump(), "question_audio": speech.model_dump()}


def _event(db: AsyncSession, interview_id: int, node: str, input_chars: int, output_chars: int, started: float, outcome: str):
    from app.models.models import InterviewEvent

    return InterviewEvent(
        interview_id=interview_id,
        node=node,
        input_chars=input_chars,
        output_chars=output_chars,
        latency_ms=int((time.perf_counter() - started) * 1000),
        outcome=outcome,
    )

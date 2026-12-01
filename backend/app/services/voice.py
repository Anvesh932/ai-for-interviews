"""Voice provider boundary: speech-to-text and text-to-speech.

Same contract as app/core/ai.py: features declare what they need, get a working
call or a typed MissingSpeechKeyError. Both calls are async so the route never
blocks the event loop on network I/O.

- STT: OpenAI-compatible `/audio/transcriptions` at LLM_BASE_URL — Groq's free
  whisper-large-v3 by default.
- TTS: edge-tts (keyless) by default; Deepgram when TTS_PROVIDER=deepgram and
  its key is set.
"""

import base64
from typing import Literal

import httpx
from pydantic import BaseModel

from app.core.config import get_settings


class MissingSpeechKeyError(RuntimeError):
    def __init__(self, env_var: str = "LLM_API_KEY", feature: str = "voice transcription") -> None:
        self.env_var = env_var
        self.feature = feature
        super().__init__(
            f"Feature '{feature}' requires {env_var}, which is not configured. "
            f"Set it in .env and restart."
        )


class VoiceProviderError(RuntimeError):
    """Raised when the provider call itself fails (network, quota, bad audio)."""


class Transcript(BaseModel):
    text: str
    confidence: float


class SynthesizedSpeech(BaseModel):
    audio_base64: str
    mimetype: str


async def transcribe_audio(data: bytes, mimetype: str) -> Transcript:
    """Batch STT: one recorded utterance → transcript."""
    settings = get_settings()
    if not settings.llm_api_key:
        raise MissingSpeechKeyError()
    # Providers infer the audio format from the multipart filename's extension,
    # so derive one from the mimetype (browsers send e.g. audio/webm with no name).
    ext = {
        "audio/webm": "webm", "audio/mpeg": "mp3", "audio/mp4": "m4a",
        "audio/ogg": "ogg", "audio/wav": "wav", "audio/x-wav": "wav",
        "audio/opus": "opus", "audio/flac": "flac",
    }.get(mimetype.split(";", 1)[0].strip().lower(), "webm")
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{settings.llm_base_url.rstrip('/')}/audio/transcriptions",
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                files={"file": (f"audio.{ext}", data, mimetype)},
                data={"model": settings.stt_model},
            )
    except httpx.HTTPError as exc:
        raise VoiceProviderError(f"STT provider unreachable: {exc}") from exc
    if response.status_code != 200:
        raise VoiceProviderError(f"STT failed ({response.status_code}): {response.text[:200]}")
    body = response.json()
    text = (body.get("text") or "").strip()
    if not text:
        raise VoiceProviderError("transcription produced no text — is the audio silent?")
    return Transcript(text=text, confidence=float(body.get("confidence", 0.0) or 0.0))


async def _synthesize_deepgram(text: str) -> SynthesizedSpeech:
    settings = get_settings()
    if not settings.deepgram_api_key:
        raise MissingSpeechKeyError("DEEPGRAM_API_KEY", "voice synthesis")
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                "https://api.deepgram.com/v1/speak",
                params={"model": "aura-asteroid-en"},
                headers={"Authorization": f"Token {settings.deepgram_api_key}", "Content-Type": "application/json"},
                json={"text": text},
            )
    except httpx.HTTPError as exc:
        raise VoiceProviderError(f"Deepgram TTS unreachable: {exc}") from exc
    if response.status_code != 200:
        raise VoiceProviderError(f"Deepgram TTS failed ({response.status_code}): {response.text[:200]}")
    return SynthesizedSpeech(
        audio_base64=base64.b64encode(response.content).decode("ascii"),
        mimetype=response.headers.get("Content-Type", "audio/mp3"),
    )


async def _synthesize_edge(text: str) -> SynthesizedSpeech:
    settings = get_settings()
    try:
        import edge_tts

        communicate = edge_tts.Communicate(text, settings.tts_voice)
        buffer = bytearray()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                buffer.extend(chunk["data"])
    except Exception as exc:  # noqa: BLE001 — edge-tts raises assorted network errors
        raise VoiceProviderError(f"edge-tts synthesis failed: {exc}") from exc
    if not buffer:
        raise VoiceProviderError("edge-tts produced no audio")
    return SynthesizedSpeech(
        audio_base64=base64.b64encode(bytes(buffer)).decode("ascii"),
        mimetype="audio/mp3",
    )


async def synthesize_speech(text: str, provider: Literal["edge", "deepgram"] | None = None) -> SynthesizedSpeech:
    settings = get_settings()
    chosen = provider or settings.tts_provider
    if chosen == "deepgram":
        return await _synthesize_deepgram(text)
    return await _synthesize_edge(text)

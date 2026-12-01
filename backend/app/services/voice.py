"""Deepgram boundary: speech-to-text and text-to-speech.

Same contract as app/core/ai.py: features declare what they need, get a working
call or a typed MissingAIKeyError that the HTTP layer maps to 503 naming the
env var. v1 uses batch REST endpoints — one recorded utterance per turn — with
websocket streaming documented as the v2 upgrade path (the endpoint contract
does not change when the transport does).
"""

import base64

import httpx
from pydantic import BaseModel

from app.core.config import get_settings


class MissingSpeechKeyError(RuntimeError):
    def __init__(self) -> None:
        self.env_var = "DEEPGRAM_API_KEY"
        super().__init__(
            "Feature 'voice interview' requires DEEPGRAM_API_KEY, which is not "
            "configured. Set it in .env and restart."
        )


class VoiceProviderError(RuntimeError):
    """Raised when the Deepgram call itself fails (network, quota, bad audio)."""


class Transcript(BaseModel):
    text: str
    confidence: float


class SynthesizedSpeech(BaseModel):
    audio_base64: str
    mimetype: str


def _api_key() -> str:
    key = get_settings().deepgram_api_key
    if not key:
        raise MissingSpeechKeyError()
    return key


def transcribe_audio(data: bytes, mimetype: str) -> Transcript:
    """Batch STT: one recorded utterance → transcript."""
    settings = get_settings()
    try:
        response = httpx.post(
            "https://api.deepgram.com/v1/listen",
            params={"model": "nova-2", "smart_format": "true", "punctuate": "true"},
            headers={"Authorization": f"Token {_api_key()}", "Content-Type": mimetype},
            content=data,
            timeout=60,
        )
    except httpx.HTTPError as exc:
        raise VoiceProviderError(f"Deepgram STT unreachable: {exc}") from exc
    if response.status_code != 200:
        raise VoiceProviderError(f"Deepgram STT failed ({response.status_code}): {response.text[:200]}")
    results = response.json().get("results", {})
    channels = results.get("channels", [])
    alternatives = channels[0].get("alternatives", []) if channels else []
    if not alternatives or not alternatives[0].get("transcript", "").strip():
        raise VoiceProviderError("transcription produced no text — is the audio silent?")
    alt = alternatives[0]
    return Transcript(text=alt["transcript"].strip(), confidence=float(alt.get("confidence", 0.0)))


def synthesize_speech(text: str) -> SynthesizedSpeech:
    """TTS: question text → audio bytes (base64-encoded for the JSON response)."""
    settings = get_settings()
    try:
        response = httpx.post(
            "https://api.deepgram.com/v1/speak",
            params={"model": "aura-asteroid-en"},
            headers={"Authorization": f"Token {_api_key()}", "Content-Type": "application/json"},
            json={"text": text},
            timeout=60,
        )
    except httpx.HTTPError as exc:
        raise VoiceProviderError(f"Deepgram TTS unreachable: {exc}") from exc
    if response.status_code != 200:
        raise VoiceProviderError(f"Deepgram TTS failed ({response.status_code}): {response.text[:200]}")
    return SynthesizedSpeech(
        audio_base64=base64.b64encode(response.content).decode("ascii"),
        mimetype=response.headers.get("Content-Type", "audio/mp3"),
    )

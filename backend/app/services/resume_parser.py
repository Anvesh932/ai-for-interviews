"""Resume text extraction and LLM structured parsing."""

import io
import json

from pypdf import PdfReader

from app.core.ai import get_openai_client, parse_structured
from app.schemas.schemas import ParsedResume

MAX_TEXT_CHARS = 50_000

PARSE_SYSTEM_PROMPT = (
    "You are a meticulous resume parser. Extract the structured data requested. "
    "Copy facts from the resume; never invent values. When a field is absent, "
    "leave it null or omit it. Dates are not required."
)


def extract_text(filename: str, data: bytes) -> str:
    """Extract text from PDF or plain text. Raises ValueError when nothing
    extractable is found — callers map that to HTTP 422."""
    if not data:
        raise ValueError("uploaded file is empty")
    if filename.lower().endswith(".pdf"):
        try:
            reader = PdfReader(io.BytesIO(data))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
        except Exception as exc:  # noqa: BLE001 — pypdf raises assorted types
            raise ValueError(f"unreadable PDF: {exc}") from exc
    else:
        text = data.decode("utf-8", errors="replace")
    text = text.strip()
    if not text:
        raise ValueError("no extractable text found in resume")
    return text[:MAX_TEXT_CHARS]


def parse_resume(resume_text: str) -> ParsedResume:
    client = get_openai_client("resume-parsing")
    return parse_structured(client, ParsedResume, PARSE_SYSTEM_PROMPT, resume_text)


def dumps(obj) -> str:
    return json.dumps(obj, ensure_ascii=False)

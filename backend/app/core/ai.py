"""AI provider boundary.

Every AI feature funnels through here so that "key not configured" is one
well-defined failure, not scattered AttributeError crashes. Features declare
what they need and get a configured client or a typed error that the HTTP
layer maps to 503 with the exact env var name.
"""

import openai
from pydantic import BaseModel

from app.core.config import get_settings


class MissingAIKeyError(RuntimeError):
    """Raised when an AI feature is used without its required key configured."""

    def __init__(self, env_var: str, feature: str) -> None:
        self.env_var = env_var
        self.feature = feature
        super().__init__(
            f"Feature '{feature}' requires {env_var}, which is not configured. "
            f"Set it in .env and restart."
        )


class AIUnavailableError(RuntimeError):
    """Raised when the provider call itself fails (network, quota, model)."""


def get_openai_client(feature: str) -> openai.OpenAI:
    key = get_settings().openai_api_key
    if not key:
        raise MissingAIKeyError("OPENAI_API_KEY", feature)
    return openai.OpenAI(api_key=key)


def parse_structured[T: BaseModel](client: openai.OpenAI, schema: type[T], system: str, user: str) -> T:
    """Call the LLM with structured outputs and return a schema-validated result."""
    settings = get_settings()
    try:
        response = client.responses.parse(
            model=settings.openai_model,
            input=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            text_format=schema,
        )
    except openai.APIError as exc:  # network, quota, model errors — not config
        raise AIUnavailableError(f"OpenAI call failed: {exc}") from exc
    return response.output_parsed

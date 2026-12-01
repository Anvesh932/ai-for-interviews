"""LLM provider boundary.

Every LLM feature funnels through here so that "key not configured" is one
well-defined failure, and so providers can be swapped by config alone. The
client speaks the OpenAI-compatible chat-completions protocol, which covers
OpenAI, Groq, Gemini's compatibility layer, OpenRouter, and Ollama.

Structured outputs use `response_format: json_schema` on chat completions —
the portable subset — with pydantic validation as the real gate.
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
    """Raised when the provider call itself fails (network, quota, schema)."""


def get_llm_client(feature: str) -> openai.OpenAI:
    settings = get_settings()
    if not settings.llm_api_key:
        raise MissingAIKeyError("LLM_API_KEY", feature)
    return openai.OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)


def _strict_json_schema(schema: type[BaseModel]) -> dict:
    """Pydantic JSON schema made strict-mode compatible.

    OpenAI's strict mode (and providers that mirror it, like Groq) requires:
    - `additionalProperties: false` on every object,
    - `required` listing EVERY property (optional fields must be expressed as
      anyOf-with-null in the type instead),
    - no `default` values in the schema.

    Pydantic's model_json_schema violates all three when models have optional
    fields, so we rewrite it: every property becomes required and `default`
    keys are stripped (an absent optional field is just null/missing and the
    pydantic model still validates)."""
    raw = schema.model_json_schema()

    def tighten(node):
        if isinstance(node, dict):
            if "properties" in node:
                node["additionalProperties"] = False
                node["required"] = list(node["properties"].keys())
            node.pop("default", None)
            for value in node.values():
                tighten(value)
        elif isinstance(node, list):
            for item in node:
                tighten(item)

    tighten(raw)
    if "type" not in raw:  # tolerate nested-only schemas
        raw["type"] = "object"
    return raw


def parse_structured[T: BaseModel](client: openai.OpenAI, schema: type[T], system: str, user: str) -> T:
    """Call the configured LLM with a JSON-schema structured output and return
    a pydantic-validated result. Pydantic is the real gate: a provider that
    ignores or loosens the schema cannot poison the pipeline."""
    settings = get_settings()
    try:
        response = client.chat.completions.create(
            model=settings.llm_model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": schema.__name__,
                    "strict": True,
                    "schema": _strict_json_schema(schema),
                },
            },
            temperature=0,
        )
        content = response.choices[0].message.content
    except openai.APIError as exc:  # network, quota, model errors — not config
        raise AIUnavailableError(f"LLM call failed: {exc}") from exc

    try:
        return schema.model_validate_json(content)
    except Exception as exc:
        raise AIUnavailableError(
            f"LLM returned a response violating the {schema.__name__} schema: {exc}"
        ) from exc

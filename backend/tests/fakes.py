"""Test doubles: a deterministic fake OpenAI client and a fake embedding fn.

These stub the ONE seam the app defines (app/core/ai.py get_llm_client and
the injected embed_fn), so tests run without keys or network.
"""

import hashlib

from app.schemas.schemas import ParsedResume, Recommendation


class FakeEmbeddings:
    """Deterministic hash-based embeddings (dim 64). Same text -> same vector."""

    dim = 64

    def __call__(self, texts: list[str]) -> list[list[float]]:
        return [self._one(t) for t in texts]

    def _one(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        for token in text.lower().split():
            h = int(hashlib.sha256(token.encode()).hexdigest(), 16)
            vec[h % self.dim] += 1.0
        norm = sum(v * v for v in vec) ** 0.5 or 1.0
        return [v / norm for v in vec]


class FakeOpenAI:
    """Mimics an OpenAI-compatible chat client for the structured-parse path:
    chat.completions.create(response_format=json_schema) returns the scripted
    result serialized as JSON. Parsed results are consumed in order."""

    def __init__(self, parsed_results: list) -> None:
        self._results = list(parsed_results)
        self.chat = self._ChatAPI(self)
        self.parse_calls: list[str] = []

    class _ChatAPI:
        def __init__(self, parent) -> None:
            self.completions = self._CompletionsAPI(parent)

        class _CompletionsAPI:
            def __init__(self, parent) -> None:
                self._parent = parent

            def create(self, model: str, messages: list, response_format: dict, temperature: float):
                parent = self._parent
                parent.parse_calls.append(messages[-1]["content"])
                if not parent._results:
                    raise AssertionError("FakeOpenAI ran out of configured parsed results")
                result = parent._results.pop(0)
                return _FakeCompletion(result.model_dump_json())


class _FakeCompletion:
    def __init__(self, content: str) -> None:
        self.choices = [_FakeChoice(content)]


class _FakeChoice:
    def __init__(self, content: str) -> None:
        self.message = _FakeMessage(content)


class _FakeMessage:
    def __init__(self, content: str) -> None:
        self.content = content


def fake_parsed_resume() -> ParsedResume:
    return ParsedResume(
        name="Anaya Sharma",
        email="anaya.sharma@example.com",
        phone="+91 90000 11111",
        skills=["Python", "PyTorch", "SQL", "Docker", "FastAPI", "RAG"],
        experience=[
            {"title": "ML Engineer", "company": "Acme Corp", "summary": "Built RAG pipelines with FAISS and BM25."}
        ],
        education=[{"degree": "B.Tech in Computer Science", "institution": "Example Institute of Technology", "year": "2019-2023"}],
    )


def fake_recommendation(overall: int = 88) -> Recommendation:
    # All criteria equal the overall, so the 'overall == rounded average' rule holds.
    return Recommendation(
        overall_score=overall,
        criteria={"skills_match": overall, "experience_relevance": overall, "education_fit": overall},
        strengths=["PyTorch and RAG experience cited in Acme Corp role"],
        gaps=["No mention of Kubernetes"],
        recommendation="strong_match" if overall >= 80 else "match",
    )

"""Test doubles: a deterministic fake OpenAI client and a fake embedding fn.

These stub the ONE seam the app defines (app/core/ai.py get_openai_client and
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


class FakeParsedCall:
    def __init__(self, result) -> None:
        self._result = result
        self.input_text = None

    def parse(self, model: str, input: list, text_format):  # noqa: A002 — mirrors openai kwarg
        self.input_text = input[-1]["content"]
        return _FakeResponse(self._result)


class _FakeResponse:
    def __init__(self, result) -> None:
        self.output_parsed = result

    def model_dump_json(self) -> str:
        return self.output_parsed.model_dump_json()


class FakeOpenAI:
    """Mimics the two client calls the app makes: embeddings.create and
    responses.parse. Callers configure the parsed results they expect."""

    def __init__(self, parsed_results: list) -> None:
        self._results = list(parsed_results)
        self.embeddings = self._EmbeddingsAPI(self)
        self.responses = self._ResponsesAPI(self)
        self.parse_calls: list[str] = []

    class _EmbeddingsAPI:
        def __init__(self, parent) -> None:
            self._parent = parent

        def create(self, model: str, input: list):  # noqa: A002
            vectors = FakeEmbeddings()(input)

            class _Item:
                def __init__(self, embedding) -> None:
                    self.embedding = embedding

            class _Data(list):
                pass

            return _Data(_Item(v) for v in vectors)

    class _ResponsesAPI:
        def __init__(self, parent) -> None:
            self._parent = parent

        def parse(self, model: str, input: list, text_format):  # noqa: A002
            parent = self._parent
            parent.parse_calls.append(input[-1]["content"])
            if not parent._results:
                raise AssertionError("FakeOpenAI ran out of configured parsed results")
            result = parent._results.pop(0)
            return _FakeResponse(result)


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

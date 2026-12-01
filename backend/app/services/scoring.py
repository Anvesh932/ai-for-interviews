"""Retrieval-augmented, rubric-based resume scoring."""

from app.core.ai import get_openai_client, parse_structured
from app.schemas.schemas import Recommendation
from app.services import vector_store

SCORE_SYSTEM_PROMPT = (
    "You are a technical recruiter scoring a resume against a job description. "
    "You are given the job description and RETRIEVED EXCERPTS of the candidate's "
    "resume (chosen by semantic search — they may not cover everything). Judge "
    "only on the evidence provided; do not assume unmentioned skills. Scores are "
    "0-100 integers. 'overall_score' must equal the rounded average of the three "
    "criteria. In strengths and gaps, cite the specific evidence you used."
)

SCORE_USER_TEMPLATE = """JOB DESCRIPTION
{jd}

RETRIEVED RESUME EVIDENCE
{evidence}
"""


def score_application(resume_text_unused: str, job_description: str, application_id: int, embed_fn) -> Recommendation:
    """Score one application against its job description.

    Retrieval happens here, not in the caller, so the scoring path is
    self-contained: embed the JD, pull the most relevant resume chunks, and let
    the LLM judge on that evidence only.
    """
    evidence = vector_store.retrieve_evidence(job_description, application_id, embed_fn)
    if not evidence:
        raise ValueError("no resume evidence found in the vector store — re-upload the resume")
    evidence_text = "\n---\n".join(chunk.document for chunk in evidence)
    user = SCORE_USER_TEMPLATE.format(jd=job_description, evidence=evidence_text)
    client = get_openai_client("resume-scoring")
    return parse_structured(client, Recommendation, SCORE_SYSTEM_PROMPT, user)

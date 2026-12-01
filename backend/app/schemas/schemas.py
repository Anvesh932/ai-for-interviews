"""Pydantic schemas for the screening API.

ParsedResume and Recommendation are ALSO used as the OpenAI structured-output
schemas (see services/resume_parser.py and services/scoring.py) — one type
serves both the LLM contract and the API contract.
"""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


# --- LLM output contracts ----------------------------------------------------


class ExperienceEntry(BaseModel):
    title: str | None = None
    company: str | None = None
    summary: str | None = None


class EducationEntry(BaseModel):
    degree: str | None = None
    institution: str | None = None
    year: str | None = None


class ParsedResume(BaseModel):
    """The structured output the LLM must produce from a resume."""

    name: str | None = None
    email: str | None = None
    phone: str | None = None
    skills: list[str] = []
    experience: list[ExperienceEntry] = []
    education: list[EducationEntry] = []


class ScoreCriteria(BaseModel):
    skills_match: int = Field(ge=0, le=100)
    experience_relevance: int = Field(ge=0, le=100)
    education_fit: int = Field(ge=0, le=100)


class Recommendation(BaseModel):
    """The structured output the LLM must produce for a score."""

    overall_score: int = Field(ge=0, le=100)
    criteria: ScoreCriteria
    strengths: list[str]
    gaps: list[str]
    recommendation: Literal["strong_match", "match", "weak_match", "no_match"]


# --- API contracts -----------------------------------------------------------


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)


class JobRead(BaseModel):
    id: int
    title: str
    description: str
    created_at: datetime

    model_config = {"from_attributes": True}


class CandidateCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=50)


class CandidateRead(BaseModel):
    id: int
    name: str
    email: str | None
    phone: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ApplicationRead(BaseModel):
    id: int
    candidate_id: int
    job_id: int
    resume_filename: str | None
    resume_text: str | None
    parsed: ParsedResume | None = None
    parsed_at: datetime | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ScoreRead(BaseModel):
    id: int
    application_id: int
    run_number: int
    overall_score: int
    criteria: ScoreCriteria
    strengths: list[str]
    gaps: list[str]
    recommendation: str
    model_used: str
    created_at: datetime

    model_config = {"from_attributes": True}

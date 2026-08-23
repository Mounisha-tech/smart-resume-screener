from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class LLMMatchEvaluation(BaseModel):
    match_score: float = Field(..., ge=1.0, le=10.0, description="Overall fit rating between 1.0 and 10.0")
    fit_level: str = Field(..., description="Strong Match (8-10), Moderate Fit (5-7.9), or Low Fit (1-4.9)")
    skills_score: Optional[float] = Field(None, ge=1.0, le=10.0, description="Skills fit score from 1 to 10")
    experience_score: Optional[float] = Field(None, ge=1.0, le=10.0, description="Experience fit score from 1 to 10")
    strengths: List[str] = Field(default_factory=list, description="Key candidate strengths matching the job requirements")
    missing_skills: List[str] = Field(default_factory=list, description="Missing skills, gaps, or under-qualified areas")
    justification: str = Field(..., description="Detailed, objective explanation justifying the score and recommendation")


class ScreeningRequest(BaseModel):
    job_id: int
    resume_ids: Optional[List[int]] = Field(None, description="Optional list of specific resume IDs to screen. If omitted, all resumes are screened.")
    min_score: Optional[float] = Field(1.0, ge=1.0, le=10.0, description="Minimum score filter for shortlisting")


class SingleScreeningRequest(BaseModel):
    resume_text: str
    job_text: str


class CandidateMatchResult(BaseModel):
    screening_id: Optional[int] = None
    resume_id: int
    candidate_name: Optional[str]
    filename: str
    match_score: float
    fit_level: str
    skills_score: Optional[float] = None
    experience_score: Optional[float] = None
    skills: List[str] = []
    experience_years: Optional[float] = None
    strengths: List[str]
    missing_skills: List[str]
    justification: str
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ScreeningBatchResponse(BaseModel):
    job_id: int
    job_title: str
    total_screened: int
    shortlisted_count: int
    min_score_threshold: float
    results: List[CandidateMatchResult]

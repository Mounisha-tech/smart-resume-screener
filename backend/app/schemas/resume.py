from typing import List, Optional, Any, Dict
from datetime import datetime
from pydantic import BaseModel, Field


class EducationItem(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    year: Optional[str] = None


class ParsedCandidateData(BaseModel):
    candidate_name: Optional[str] = Field(None, description="Full name of candidate")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    skills: List[str] = Field(default_factory=list, description="List of technical and professional skills")
    experience_years: Optional[float] = Field(None, description="Estimated total years of relevant work experience")
    experience_summary: Optional[str] = Field(None, description="Concise summary of candidate's career experience")
    education: List[Dict[str, Any]] = Field(default_factory=list, description="Education details (degrees, universities)")


class ResumeBase(BaseModel):
    filename: str
    file_type: str = "pdf"


class ResumeCreate(ResumeBase):
    raw_text: str
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = []
    experience_years: Optional[float] = None
    experience_summary: Optional[str] = None
    education: List[Dict[str, Any]] = []


class ResumeResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    candidate_name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    skills: List[str]
    experience_years: Optional[float]
    experience_summary: Optional[str]
    education: List[Any]
    created_at: datetime

    model_config = {"from_attributes": True}


class ResumeDetailResponse(ResumeResponse):
    raw_text: str
    screening_count: int = 0

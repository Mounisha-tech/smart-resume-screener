from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class JobDescriptionBase(BaseModel):
    title: str = Field(..., json_schema_extra={"example": "Senior Python Backend Engineer"})
    department: Optional[str] = Field(None, json_schema_extra={"example": "Engineering"})
    raw_text: str = Field(..., description="Full text or requirements of the job description")
    required_skills: List[str] = Field(default_factory=list, json_schema_extra={"example": ["Python", "FastAPI", "PostgreSQL", "Docker"]})
    min_experience_years: Optional[float] = Field(None, json_schema_extra={"example": 3.0})


class JobDescriptionCreate(JobDescriptionBase):
    pass


class JobDescriptionResponse(BaseModel):
    id: int
    title: str
    department: Optional[str]
    raw_text: str
    required_skills: List[str]
    min_experience_years: Optional[float]
    created_at: datetime

    model_config = {"from_attributes": True}

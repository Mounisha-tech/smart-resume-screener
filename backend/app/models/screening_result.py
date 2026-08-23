from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from backend.app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class ScreeningResult(Base):
    __tablename__ = "screening_results"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    
    # Matching Scores & Categorization
    match_score = Column(Float, nullable=False)  # 1.0 - 10.0 scale
    fit_level = Column(String(50), nullable=False)  # "Strong Match", "Moderate Fit", "Low Fit"
    skills_score = Column(Float, nullable=True)
    experience_score = Column(Float, nullable=True)
    
    # Analysis & Explanations
    strengths = Column(JSON, default=list)  # Key matching strengths
    missing_skills = Column(JSON, default=list)  # Gaps or missing qualifications
    justification = Column(Text, nullable=False)  # Human-readable LLM reasoning
    
    created_at = Column(DateTime(timezone=True), default=utc_now)

    # Relationships
    resume = relationship("Resume", back_populates="screening_results")
    job = relationship("JobDescription", back_populates="screening_results")

    def __repr__(self):
        return f"<ScreeningResult resume_id={self.resume_id} job_id={self.job_id} score={self.match_score}>"

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON
from sqlalchemy.orm import relationship
from backend.app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    department = Column(String(100), nullable=True)
    raw_text = Column(Text, nullable=False)
    
    # Optional parsed requirements
    required_skills = Column(JSON, default=list)
    min_experience_years = Column(Float, nullable=True)
    
    created_at = Column(DateTime(timezone=True), default=utc_now)

    # Relationships
    screening_results = relationship("ScreeningResult", back_populates="job", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<JobDescription id={self.id} title={self.title}>"

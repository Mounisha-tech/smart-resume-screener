from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, JSON
from sqlalchemy.orm import relationship
from backend.app.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=True)
    file_type = Column(String(20), default="pdf")  # "pdf" or "txt"
    raw_text = Column(Text, nullable=False)

    # Extracted structured fields
    candidate_name = Column(String(255), nullable=True, index=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    skills = Column(JSON, default=list)  # ["Python", "FastAPI", "Docker"]
    experience_years = Column(Float, nullable=True)
    experience_summary = Column(Text, nullable=True)
    education = Column(JSON, default=list)  # [{"degree": "BS CS", "institution": "...", "year": "2020"}]

    created_at = Column(DateTime(timezone=True), default=utc_now)

    # Relationships
    screening_results = relationship("ScreeningResult", back_populates="resume", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Resume id={self.id} candidate={self.candidate_name or self.filename}>"

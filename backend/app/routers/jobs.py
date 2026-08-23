from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.job_description import JobDescription
from backend.app.schemas.job import JobDescriptionCreate, JobDescriptionResponse

router = APIRouter(prefix="/api/jobs", tags=["Job Descriptions"])


@router.post("", response_model=JobDescriptionResponse, status_code=status.HTTP_201_CREATED)
def create_job(job_in: JobDescriptionCreate, db: Session = Depends(get_db)):
    """Create and persist a new job description."""
    if not job_in.title.strip() or not job_in.raw_text.strip():
        raise HTTPException(status_code=400, detail="Job title and description text are required.")

    db_job = JobDescription(
        title=job_in.title.strip(),
        department=job_in.department.strip() if job_in.department else None,
        raw_text=job_in.raw_text.strip(),
        required_skills=job_in.required_skills,
        min_experience_years=job_in.min_experience_years
    )
    db.add(db_job)
    db.commit()
    db.refresh(db_job)
    return db_job


@router.get("", response_model=List[JobDescriptionResponse])
def get_all_jobs(db: Session = Depends(get_db)):
    """List all available job descriptions."""
    jobs = db.query(JobDescription).order_by(JobDescription.created_at.desc()).all()
    return jobs


@router.get("/{job_id}", response_model=JobDescriptionResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get single job description by ID."""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    return job


@router.delete("/{job_id}", status_code=status.HTTP_200_OK)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a job description and associated screening results."""
    job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")
    db.delete(job)
    db.commit()
    return {"message": f"Job description {job_id} successfully deleted"}

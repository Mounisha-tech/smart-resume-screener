import os
import shutil
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.config import settings
from backend.app.models.resume import Resume
from backend.app.models.screening_result import ScreeningResult
from backend.app.schemas.resume import ResumeResponse, ResumeDetailResponse
from backend.app.services.parser_service import parser_service
from backend.app.services.llm_service import llm_service

router = APIRouter(prefix="/api/resumes", tags=["Resumes"])


@router.post("/upload", response_model=List[ResumeResponse], status_code=status.HTTP_201_CREATED)
async def upload_resumes(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload one or multiple resumes (PDF or TXT).
    Extracts raw text, analyzes candidate structure via LLM, and persists in SQLite database.
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided.")

    saved_resumes = []

    for file in files:
        filename = file.filename or "uploaded_resume.txt"
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext not in [".pdf", ".txt"]:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format '{file_ext}' for file '{filename}'. Only .pdf and .txt are supported."
            )

        content = await file.read()
        if not content:
            continue

        # Save file to disk
        safe_filename = f"{os.urandom(6).hex()}_{filename}"
        file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
        with open(file_path, "wb") as f:
            f.write(content)

        # 1. Parse text
        try:
            raw_text = parser_service.parse_file(filename, content)
        except Exception as e:
            raise HTTPException(status_code=422, detail=f"Failed to parse text from {filename}: {str(e)}")

        if not raw_text.strip():
            raw_text = f"Resume content for {filename} (Empty or non-extractable text)"

        # 2. Extract structured data via LLM
        parsed_data = await llm_service.extract_candidate_data(raw_text)

        # 3. Save to Database
        db_resume = Resume(
            filename=filename,
            file_path=file_path,
            file_type="pdf" if file_ext == ".pdf" else "txt",
            raw_text=raw_text,
            candidate_name=parsed_data.candidate_name,
            email=parsed_data.email,
            phone=parsed_data.phone,
            skills=parsed_data.skills,
            experience_years=parsed_data.experience_years,
            experience_summary=parsed_data.experience_summary,
            education=parsed_data.education
        )
        db.add(db_resume)
        db.commit()
        db.refresh(db_resume)

        saved_resumes.append(db_resume)

    return saved_resumes


@router.get("", response_model=List[ResumeResponse])
def get_all_resumes(db: Session = Depends(get_db)):
    """Retrieves all parsed resumes stored in the database."""
    resumes = db.query(Resume).order_by(Resume.created_at.desc()).all()
    return resumes


@router.get("/{resume_id}", response_model=ResumeDetailResponse)
def get_resume(resume_id: int, db: Session = Depends(get_db)):
    """Retrieves details of a single resume by ID."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    screening_count = db.query(ScreeningResult).filter(ScreeningResult.resume_id == resume_id).count()

    return ResumeDetailResponse(
        id=resume.id,
        filename=resume.filename,
        file_type=resume.file_type,
        candidate_name=resume.candidate_name,
        email=resume.email,
        phone=resume.phone,
        skills=resume.skills or [],
        experience_years=resume.experience_years,
        experience_summary=resume.experience_summary,
        education=resume.education or [],
        created_at=resume.created_at,
        raw_text=resume.raw_text,
        screening_count=screening_count
    )


@router.delete("/{resume_id}", status_code=status.HTTP_200_OK)
def delete_resume(resume_id: int, db: Session = Depends(get_db)):
    """Deletes a resume and associated screening history."""
    resume = db.query(Resume).filter(Resume.id == resume_id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    # Attempt to remove file from disk
    if resume.file_path and os.path.exists(resume.file_path):
        try:
            os.remove(resume.file_path)
        except OSError:
            pass

    db.delete(resume)
    db.commit()
    return {"message": f"Resume {resume_id} successfully deleted"}


@router.delete("", status_code=status.HTTP_200_OK)
def clear_all_resumes(db: Session = Depends(get_db)):
    """Clears all resumes from database (useful for resetting demo)."""
    db.query(Resume).delete()
    db.commit()
    return {"message": "All resumes deleted successfully"}

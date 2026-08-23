from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.resume import Resume
from backend.app.models.job_description import JobDescription
from backend.app.models.screening_result import ScreeningResult
from backend.app.schemas.screening import (
    ScreeningRequest,
    ScreeningBatchResponse,
    CandidateMatchResult,
    SingleScreeningRequest,
    LLMMatchEvaluation,
)
from backend.app.services.llm_service import llm_service

router = APIRouter(prefix="/api/screen", tags=["Resume Screening"])


@router.post("", response_model=ScreeningBatchResponse)
async def screen_resumes(request: ScreeningRequest, db: Session = Depends(get_db)):
    """
    Screen all or specified resumes against a target job description.
    Computes LLM match scores (1-10), fit classification, strengths, gaps, and justifications.
    Persists screening results and returns candidates ranked by match score.
    """
    # 1. Fetch Job Description
    job = db.query(JobDescription).filter(JobDescription.id == request.job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job description not found")

    # 2. Fetch Target Resumes
    query = db.query(Resume)
    if request.resume_ids:
        query = query.filter(Resume.id.in_(request.resume_ids))
    resumes = query.all()

    if not resumes:
        raise HTTPException(
            status_code=400,
            detail="No resumes available to screen. Please upload candidate resumes first."
        )

    results: List[CandidateMatchResult] = []

    for resume in resumes:
        candidate_dict = {
            "candidate_name": resume.candidate_name,
            "skills": resume.skills or [],
            "experience_years": resume.experience_years,
            "experience_summary": resume.experience_summary,
            "education": resume.education or []
        }

        # Run LLM Semantic Evaluation
        eval_result = await llm_service.evaluate_fit(
            candidate_data=candidate_dict,
            resume_text=resume.raw_text,
            job_title=job.title,
            job_description=job.raw_text
        )

        # Check existing result or create new
        existing_result = db.query(ScreeningResult).filter(
            ScreeningResult.resume_id == resume.id,
            ScreeningResult.job_id == job.id
        ).first()

        if existing_result:
            existing_result.match_score = eval_result.match_score
            existing_result.fit_level = eval_result.fit_level
            existing_result.skills_score = eval_result.skills_score
            existing_result.experience_score = eval_result.experience_score
            existing_result.strengths = eval_result.strengths
            existing_result.missing_skills = eval_result.missing_skills
            existing_result.justification = eval_result.justification
            db_record = existing_result
        else:
            db_record = ScreeningResult(
                resume_id=resume.id,
                job_id=job.id,
                match_score=eval_result.match_score,
                fit_level=eval_result.fit_level,
                skills_score=eval_result.skills_score,
                experience_score=eval_result.experience_score,
                strengths=eval_result.strengths,
                missing_skills=eval_result.missing_skills,
                justification=eval_result.justification
            )
            db.add(db_record)

        db.commit()
        db.refresh(db_record)

        match_item = CandidateMatchResult(
            screening_id=db_record.id,
            resume_id=resume.id,
            candidate_name=resume.candidate_name or resume.filename,
            filename=resume.filename,
            match_score=eval_result.match_score,
            fit_level=eval_result.fit_level,
            skills_score=eval_result.skills_score,
            experience_score=eval_result.experience_score,
            skills=resume.skills or [],
            experience_years=resume.experience_years,
            strengths=eval_result.strengths,
            missing_skills=eval_result.missing_skills,
            justification=eval_result.justification,
            created_at=db_record.created_at
        )
        results.append(match_item)

    # Sort results by match_score in descending order (highest fit first)
    results.sort(key=lambda x: x.match_score, reverse=True)

    # Filter for shortlisting threshold
    min_score = request.min_score or 1.0
    shortlisted = [r for r in results if r.match_score >= min_score]

    return ScreeningBatchResponse(
        job_id=job.id,
        job_title=job.title,
        total_screened=len(results),
        shortlisted_count=len(shortlisted),
        min_score_threshold=min_score,
        results=results
    )


@router.get("/history/{job_id}", response_model=List[CandidateMatchResult])
def get_job_screening_history(job_id: int, db: Session = Depends(get_db)):
    """Retrieves previous screening results for a specific job description."""
    records = db.query(ScreeningResult).filter(ScreeningResult.job_id == job_id).all()
    results = []
    for r in records:
        resume = db.query(Resume).filter(Resume.id == r.resume_id).first()
        results.append(
            CandidateMatchResult(
                screening_id=r.id,
                resume_id=r.resume_id,
                candidate_name=(resume.candidate_name if resume else None) or "Candidate",
                filename=(resume.filename if resume else "resume"),
                match_score=r.match_score,
                fit_level=r.fit_level,
                skills_score=r.skills_score,
                experience_score=r.experience_score,
                skills=(resume.skills if resume else []) or [],
                experience_years=(resume.experience_years if resume else None),
                strengths=r.strengths or [],
                missing_skills=r.missing_skills or [],
                justification=r.justification,
                created_at=r.created_at
            )
        )
    results.sort(key=lambda x: x.match_score, reverse=True)
    return results


@router.post("/ad-hoc", response_model=LLMMatchEvaluation)
async def screen_ad_hoc(request: SingleScreeningRequest):
    """
    Direct single comparison of raw resume text against a job description.
    Useful for quick evaluation without pre-saving to database.
    """
    if not request.resume_text.strip() or not request.job_text.strip():
        raise HTTPException(status_code=400, detail="Both resume text and job description are required.")

    # 1. Quick extract
    candidate_data = await llm_service.extract_candidate_data(request.resume_text)
    
    # 2. Evaluate
    result = await llm_service.evaluate_fit(
        candidate_data=candidate_data.model_dump(),
        resume_text=request.resume_text,
        job_title="Target Position",
        job_description=request.job_text
    )
    return result

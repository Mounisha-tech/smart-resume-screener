import pytest
from backend.app.services.llm_service import llm_service


@pytest.mark.asyncio
async def test_extract_candidate_data_mock():
    sample_resume = """
    John Doe
    john.doe@example.com | 555-123-4567
    
    Summary:
    Experienced Python Developer with 4 years of hands-on experience building FastAPI microservices.
    
    Technical Skills:
    Python, FastAPI, Docker, PostgreSQL, Redis, Git, Linux
    
    Experience:
    Backend Engineer at TechCorp (2020 - Present)
    - Developed REST APIs and microservices.
    
    Education:
    Bachelor of Science in Computer Science - State University (2020)
    """
    
    parsed = await llm_service.extract_candidate_data(sample_resume)
    assert parsed.candidate_name is not None
    assert parsed.email == "john.doe@example.com"
    assert "Python" in parsed.skills
    assert "FastAPI" in parsed.skills
    assert parsed.experience_years is not None
    assert parsed.experience_years >= 3.0


@pytest.mark.asyncio
async def test_evaluate_fit_mock():
    candidate_data = {
        "candidate_name": "John Doe",
        "skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
        "experience_years": 4.0,
        "experience_summary": "4 years of backend Python experience.",
        "education": [{"degree": "B.S. CS"}]
    }

    job_title = "Senior Backend Engineer"
    job_description = "We need 4+ years Python, FastAPI, PostgreSQL, Docker developer to build backend systems."

    eval_result = await llm_service.evaluate_fit(
        candidate_data=candidate_data,
        resume_text="Senior Python Backend developer with 4 years experience in FastAPI and Docker.",
        job_title=job_title,
        job_description=job_description
    )

    assert 1.0 <= eval_result.match_score <= 10.0
    assert eval_result.fit_level in ["Strong Match", "Moderate Fit", "Low Fit"]
    assert len(eval_result.strengths) > 0
    assert len(eval_result.justification) > 10

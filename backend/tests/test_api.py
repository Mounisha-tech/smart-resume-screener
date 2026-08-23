import io
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database import init_db

# Initialize database schema for tests
init_db()

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data


def test_create_and_get_job():
    job_payload = {
        "title": "Full Stack Engineer",
        "department": "Engineering",
        "required_skills": ["Python", "React", "SQL"],
        "min_experience_years": 2.0,
        "raw_text": "Looking for Full Stack Engineer with Python and React skills."
    }
    create_res = client.post("/api/jobs", json=job_payload)
    assert create_res.status_code == 201
    job_data = create_res.json()
    assert job_data["title"] == "Full Stack Engineer"
    assert job_data["id"] is not None

    get_res = client.get("/api/jobs")
    assert get_res.status_code == 200
    jobs = get_res.json()
    assert any(j["id"] == job_data["id"] for j in jobs)


def test_upload_and_get_resume():
    sample_txt = b"""Sarah Connor
sarah@example.com | 555-987-6543
Full Stack Engineer with 3 years experience in Python, React, and SQL.
Experience:
Software Engineer at Acme (2021 - Present)
Education:
B.S. in Computer Science (2021)"""

    files = [
        ("files", ("sarah_connor.txt", io.BytesIO(sample_txt), "text/plain"))
    ]
    upload_res = client.post("/api/resumes/upload", files=files)
    assert upload_res.status_code == 201
    resumes = upload_res.json()
    assert len(resumes) == 1
    assert resumes[0]["candidate_name"] is not None
    assert "Python" in resumes[0]["skills"]

    list_res = client.get("/api/resumes")
    assert list_res.status_code == 200
    assert len(list_res.json()) >= 1


def test_screen_resumes():
    # 1. Create a job
    job_payload = {
        "title": "Backend Python Developer",
        "department": "Backend Team",
        "required_skills": ["Python", "FastAPI", "SQL"],
        "min_experience_years": 2.0,
        "raw_text": "Need Python Backend Developer with FastAPI experience."
    }
    job_res = client.post("/api/jobs", json=job_payload)
    job_id = job_res.json()["id"]

    # 2. Trigger screening
    screen_payload = {
        "job_id": job_id,
        "min_score": 1.0
    }
    screen_res = client.post("/api/screen", json=screen_payload)
    assert screen_res.status_code == 200
    data = screen_res.json()
    assert data["job_id"] == job_id
    assert data["total_screened"] >= 1
    assert len(data["results"]) >= 1
    assert "justification" in data["results"][0]
    assert 1.0 <= data["results"][0]["match_score"] <= 10.0


def test_ad_hoc_screening():
    payload = {
        "resume_text": "Alex Turner. Senior Python Engineer with 5 years experience in FastAPI and Docker.",
        "job_text": "Senior Backend Developer required. Python, FastAPI, Docker, Microservices."
    }
    res = client.post("/api/screen/ad-hoc", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert 1.0 <= data["match_score"] <= 10.0
    assert data["fit_level"] in ["Strong Match", "Moderate Fit", "Low Fit"]
    assert len(data["justification"]) > 0

# 🎯 Smart Resume Screener

> An intelligent, production-ready AI resume screener that automatically parses candidate resumes (PDF & TXT), extracts structured profiles (skills, experience, education), and performs semantic match scoring (1–10) against job descriptions with human-readable justifications.

---

## 📑 Table of Contents
- [System Architecture](#-system-architecture)
- [Key Features](#-key-features)
- [LLM Prompt Engineering & Scoring Calibration](#-llm-prompt-engineering--scoring-calibration)
- [Project Directory Structure](#-project-directory-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Configuration](#environment-configuration)
  - [Running the Application](#running-the-application)
- [API Reference & Examples](#-api-reference--examples)
- [Running Automated Tests](#-running-automated-tests)
- [Demo Video Recording Script (2–3 Minutes)](#-demo-video-recording-script-23-minutes)

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    User([HR Recruiter / Hiring Manager])
    
    subgraph UI ["Frontend Dashboard (HTML5 / Tailwind CSS / Vanilla JS)"]
        UI_Upload["Drag & Drop Resumes (PDF / TXT)"]
        UI_Job["Select / Create Job Description"]
        UI_Results["Ranked Candidate Leaderboard & Justifications"]
    end
    
    subgraph API ["FastAPI Backend Layer"]
        Router_Resume["/api/resumes - Ingestion & Listing"]
        Router_Job["/api/jobs - Job Management"]
        Router_Screen["/api/screen - Semantic Evaluation"]
    end
    
    subgraph Services ["Core Services"]
        Parser["ResumeParserService (pypdf & text normalizer)"]
        LLM["LLMService (OpenAI / Gemini / Heuristic Fallback)"]
    end
    
    subgraph Storage ["Persistence Layer"]
        DB[(SQLite Database via SQLAlchemy)]
        Filesystem["uploads/ Directory"]
    end
    
    User --> UI
    UI --> Router_Resume & Router_Job & Router_Screen
    Router_Resume --> Parser
    Parser --> LLM
    Router_Screen --> LLM
    Router_Resume & Router_Job & Router_Screen --> DB
    Router_Resume --> Filesystem
    Router_Screen --> UI_Results
```

---

## ✨ Key Features

1. **Multi-Format Resume Ingestion**:
   - Parses both **PDF** (via `pypdf`) and **Plain Text (.txt)** documents.
   - Robust text cleaning, whitespace normalization, and encoding handling.

2. **Structured Profile Extraction**:
   - Converts unstructured text into structured JSON: Full Name, Contact Info (Email, Phone), Technical & Domain Skills Array, Total Years of Experience, Professional Summary, and Education History.

3. **Semantic Fit Evaluation & Scoring (1–10 Scale)**:
   - Uses advanced LLM prompt engineering to evaluate candidate fit against job requirements.
   - Outputs:
     - **Overall Fit Score**: Calibrated 1.0 to 10.0 rating.
     - **Fit Level**: `Strong Match` (8.0–10.0), `Moderate Fit` (5.0–7.9), `Low Fit` (1.0–4.9).
     - **Matching Strengths**: Bulleted list of candidate strengths matching core requirements.
     - **Missing Skills & Gaps**: Bulleted list of missing qualifications or under-qualified areas.
     - **Executive Justification**: Objective 3–5 sentence hiring recommendation.

4. **Dual Provider & Zero-Friction Fallback**:
   - Supports **OpenAI** (`gpt-4o-mini`, `gpt-4o`) and **Google Gemini** (`gemini-1.5-flash`).
   - Includes an intelligent rule-based / semantic fallback provider so the system runs smoothly out of the box even before API keys are configured.

5. **Interactive Recruiter Dashboard**:
   - Single-page dashboard to upload resumes, create job descriptions, adjust shortlisting score thresholds in real time, and inspect candidate rankings and raw parsed text.
   - Includes a **"Load Sample Data"** button for instant 1-click evaluation.

6. **SQLite Persistence**:
   - Stored with SQLAlchemy ORM models (`Resume`, `JobDescription`, `ScreeningResult`) for fast querying and screening audit history.

---

## 🧠 LLM Prompt Engineering & Scoring Calibration

### 1. Resume Entity Extraction Prompt

```text
System Prompt:
You are an expert HR Data Extraction Specialist.
Your task is to parse the provided resume text and extract structured information in strictly valid JSON format.

JSON Schema:
{
  "candidate_name": "string or null",
  "email": "string or null",
  "phone": "string or null",
  "skills": ["Skill1", "Skill2", ...],
  "experience_years": 4.5,
  "experience_summary": "Concise 2-3 sentence overview of background",
  "education": [
    {
      "degree": "Degree name",
      "institution": "University name",
      "year": "Graduation year"
    }
  ]
}
```

### 2. Candidate Matching & Screening Prompt

```text
System Prompt:
You are an experienced Technical Talent Acquisition Lead and Hiring Manager.
Your task is to evaluate a candidate's resume profile against a given Job Description.

You must provide an objective, data-backed assessment and output strictly valid JSON matching:
{
  "match_score": 8.5,           // 1.0 to 10.0 scale
  "fit_level": "Strong Match",   // "Strong Match" | "Moderate Fit" | "Low Fit"
  "skills_score": 9.0,          // 1.0 to 10.0
  "experience_score": 8.0,      // 1.0 to 10.0
  "strengths": [
    "5+ years of hands-on experience with FastAPI, Python, and PostgreSQL",
    "Demonstrated experience designing high-throughput REST APIs"
  ],
  "missing_skills": [
    "No explicit mention of GraphQL experience"
  ],
  "justification": "Candidate is an excellent match for the Senior Backend Engineer role. Their 5+ years of Python/FastAPI development and distributed systems architecture directly align with the core requirements..."
}

Scoring Calibration:
- 8.0 - 10.0: Strong Match (Meets/exceeds core requirements, highly recommended)
- 5.0 - 7.9:  Moderate Fit (Meets some requirements, notable gaps in seniority or secondary skills)
- 1.0 - 4.9:  Low Fit (Substantial mismatch in core skill stack or experience level)
```

---

## 📁 Project Directory Structure

```
smart-resume-screener/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI entry point & CORS configuration
│   │   ├── config.py                # Pydantic Settings (.env configuration)
│   │   ├── database.py              # SQLite engine & session management
│   │   ├── models/                  # SQLAlchemy ORM database models
│   │   │   ├── __init__.py
│   │   │   ├── resume.py            # Resume table
│   │   │   ├── job_description.py   # JobDescription table
│   │   │   └── screening_result.py  # ScreeningResult table
│   │   ├── schemas/                 # Pydantic validation & response schemas
│   │   │   ├── __init__.py
│   │   │   ├── resume.py
│   │   │   ├── job.py
│   │   │   └── screening.py
│   │   ├── services/                # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── parser_service.py    # PDF & TXT text extraction
│   │   │   └── llm_service.py       # OpenAI / Gemini / Heuristic LLM orchestrator
│   │   └── routers/                 # Modular API endpoints
│   │       ├── __init__.py
│   │       ├── resumes.py           # Upload, list, view, delete resumes
│   │       ├── jobs.py              # Create, list, delete jobs
│   │       └── screening.py         # Batch & ad-hoc screening
│   └── tests/                       # Unit and API integration test suite
│       ├── test_parser.py
│       ├── test_llm_service.py
│       └── test_api.py
├── frontend/                        # Web Dashboard
│   ├── index.html                   # Responsive Recruiter UI
│   ├── css/style.css                # Polished modern theme
│   └── js/app.js                    # API client & dynamic ranking logic
├── sample_data/                     # Ready-to-use sample dataset
│   ├── resumes/                     # PDF and TXT resumes
│   │   ├── alex_turner_senior_backend.pdf
│   │   ├── alex_turner_senior_backend.txt
│   │   ├── priya_patel_frontend_dev.pdf
│   │   ├── priya_patel_frontend_dev.txt
│   │   ├── jordan_lee_junior_data_scientist.pdf
│   │   └── jordan_lee_junior_data_scientist.txt
│   ├── jobs/                        # Sample job descriptions
│   │   ├── senior_backend_engineer.txt
│   │   └── frontend_react_developer.txt
│   └── generate_sample_data.py      # Data generator script
├── .env.example                     # Environment template
├── .gitignore                       # Clean gitignore
├── requirements.txt                 # Python dependencies
├── run.py                           # Single-command launcher
└── README.md                        # Project documentation
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+ (tested on Python 3.13)
- Git

### Installation

1. **Clone the repository**:
   ```bash
   git clone <your-repo-url>
   cd smart-resume-screener
   ```

2. **Create and activate a virtual environment (optional but recommended)**:
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Environment Configuration

Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

Edit `.env` to configure your preferred LLM provider:
```ini
# Choose provider: "openai", "gemini", or "mock" (offline fallback)
LLM_PROVIDER=mock

# If using OpenAI:
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini

# If using Google Gemini:
GEMINI_API_KEY=AIzaSy...
GEMINI_MODEL=gemini-1.5-flash
```

> **Note**: If no API key is set, the application operates in `mock` mode with realistic heuristic matching, so you can test immediately!

### Running the Application

Start the server using the single launcher:
```bash
python run.py
```

- 🌐 **Web Dashboard**: Open [http://localhost:8000](http://localhost:8000) in your browser.
- 📚 **Swagger API Docs**: Open [http://localhost:8000/docs](http://localhost:8000/docs).
- 📖 **ReDoc**: Open [http://localhost:8000/redoc](http://localhost:8000/redoc).

---

## 📡 API Reference & Examples

### 1. Upload Resumes
`POST /api/resumes/upload` (multipart/form-data)
```bash
curl -X POST "http://localhost:8000/api/resumes/upload" \
  -F "files=@sample_data/resumes/alex_turner_senior_backend.pdf"
```

### 2. Create Job Description
`POST /api/jobs` (JSON)
```bash
curl -X POST "http://localhost:8000/api/jobs" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Backend Engineer",
    "department": "Engineering",
    "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
    "min_experience_years": 4.0,
    "raw_text": "We are seeking a Senior Backend Engineer to build scalable microservices with Python, FastAPI, and PostgreSQL."
  }'
```

### 3. Screen Resumes Against Job
`POST /api/screen` (JSON)
```bash
curl -X POST "http://localhost:8000/api/screen" \
  -H "Content-Type: application/json" \
  -d '{
    "job_id": 1,
    "min_score": 6.0
  }'
```

### 4. Ad-Hoc Direct Screening
`POST /api/screen/ad-hoc` (JSON)
```bash
curl -X POST "http://localhost:8000/api/screen/ad-hoc" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Alex Turner: 5 years experience in Python, FastAPI, PostgreSQL, and Docker.",
    "job_text": "Looking for 4+ years Python, FastAPI, PostgreSQL engineer."
  }'
```

---

## 🧪 Running Automated Tests

Run the complete test suite using `pytest`:
```bash
pytest backend/tests -v
```

Tests cover:
- PDF and TXT text extraction and cleaning (`test_parser.py`)
- LLM data extraction and score boundary validation (`test_llm_service.py`)
- API endpoints for upload, job creation, and screening (`test_api.py`)

---

## 🎥 Demo Video Recording Script (2–3 Minutes)

Here is a recommended script for recording your 2–3 minute submission demo:

| Time | Action | What to Say |
| :--- | :--- | :--- |
| **0:00 - 0:30** | Show title page & dashboard (`http://localhost:8000`) | *"Hi everyone, this is a demo of the Smart Resume Screener. It automates candidate resume parsing from PDFs and plain text, extracts structured skills and experience, and evaluates candidate fit using calibrated LLM scoring."* |
| **0:30 - 1:00** | Click **"Load Sample Data"** or drag & drop `alex_turner_senior_backend.pdf` | *"Here we upload PDF and text resumes. The system extracts structured candidate entities including name, contact details, skill vectors, years of experience, and education, storing them in SQLite."* |
| **1:00 - 1:45** | Select **"Senior Backend Engineer"** and click **"Run AI Match & Shortlist"** | *"When we select the Job Description and trigger the screener, the LLM evaluates each candidate. It assigns an overall fit score from 1 to 10, identifies key matching strengths, detects missing qualifications or gaps, and writes a detailed hiring justification."* |
| **1:45 - 2:15** | Adjust the **Score Threshold Slider** and open candidate details modal | *"We can filter the shortlist dynamically with the threshold slider. Candidate #1, Alex Turner, scored 9.2/10 as a Strong Match due to deep FastAPI and PostgreSQL experience. In contrast, other candidates with frontend or junior backgrounds are correctly classified with moderate or low fit."* |
| **2:15 - 2:45** | Switch to **Candidate Pool** tab and open `/docs` | *"We also provide a full candidate database view and interactive OpenAPI documentation at `/docs`. The test suite covers parsing, LLM evaluation, and API routes."* |

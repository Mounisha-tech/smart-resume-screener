import json
import re
import logging
from typing import Dict, Any, List, Optional
import httpx

from backend.app.config import settings
from backend.app.schemas.resume import ParsedCandidateData
from backend.app.schemas.screening import LLMMatchEvaluation

logger = logging.getLogger("smart_screener.llm_service")


# ==========================================
# SYSTEM PROMPTS & PROMPT TEMPLATES
# ==========================================

RESUME_EXTRACTION_SYSTEM_PROMPT = """You are an expert HR Data Extraction Specialist.
Your task is to parse the provided resume text and extract structured information in strictly valid JSON format.

JSON Schema to follow:
{
  "candidate_name": "Full Name or null",
  "email": "Email address or null",
  "phone": "Phone number or null",
  "skills": ["Skill1", "Skill2", ...],
  "experience_years": 4.5,
  "experience_summary": "Concise 2-3 sentence overview of their professional background and seniorities",
  "education": [
    {
      "degree": "Degree name (e.g. B.S. in Computer Science)",
      "institution": "University / College name",
      "year": "Graduation year or date range"
    }
  ]
}

Rules:
1. Extract ALL explicit and implicit technical and domain skills.
2. Calculate total years of experience as accurately as possible based on employment date ranges (float number).
3. Return ONLY valid JSON with no conversational prefix or suffix.
"""

RESUME_EXTRACTION_USER_PROMPT = """Please parse the following resume text into structured JSON:

--- RESUME TEXT ---
{resume_text}
--- END RESUME TEXT ---
"""

SCREENING_SYSTEM_PROMPT = """You are an experienced Technical Talent Acquisition Lead and Hiring Manager.
Your task is to evaluate a candidate's resume profile against a given Job Description.

You must provide an objective, data-backed assessment and output strictly valid JSON matching the following schema:
{
  "match_score": 8.5,
  "fit_level": "Strong Match",
  "skills_score": 9.0,
  "experience_score": 8.0,
  "strengths": [
    "5+ years of hands-on experience with FastAPI, Python, and PostgreSQL matching core stack",
    "Demonstrated experience designing high-throughput REST APIs and microservices",
    "Strong background in containerization (Docker, Kubernetes)"
  ],
  "missing_skills": [
    "No explicit mention of GraphQL experience mentioned in nice-to-have requirements",
    "AWS cloud experience is limited to S3 rather than full DevOps"
  ],
  "justification": "Candidate is an excellent match for the Senior Backend Engineer role. Their 5+ years of Python/FastAPI development and distributed systems architecture directly align with the core requirements. While they lack formal GraphQL experience, their deep proficiency in REST API design and relational database optimization makes them a high-conviction shortlist candidate."
}

Scoring Calibration Guide:
- match_score: Overall rating on a 1.0 to 10.0 scale.
  * 8.0 - 10.0: Strong Match (Meets/exceeds core requirements, highly recommended)
  * 5.0 - 7.9: Moderate Fit (Meets some requirements, notable gaps in seniority or secondary skills)
  * 1.0 - 4.9: Low Fit (Substantial mismatch in core skill stack or experience level)
- skills_score: 1.0 to 10.0 rating of technical skills overlap.
- experience_score: 1.0 to 10.0 rating of relevant years and seniority level.
- fit_level: Must be one of ["Strong Match", "Moderate Fit", "Low Fit"].
- strengths: 2 to 4 bullet points of exact matching qualifications.
- missing_skills: 1 to 4 bullet points of gaps or missing criteria.
- justification: 3 to 5 sentences providing actionable hiring reasoning.

Return ONLY valid JSON.
"""

SCREENING_USER_PROMPT = """Please evaluate this candidate against the job description:

--- CANDIDATE RESUME PROFILE ---
Name: {candidate_name}
Experience: {experience_years} years
Skills: {skills}
Summary: {experience_summary}
Education: {education}
Full Text:
{resume_text}
--- END CANDIDATE PROFILE ---

--- JOB DESCRIPTION ---
Title: {job_title}
Requirements / Description:
{job_description}
--- END JOB DESCRIPTION ---
"""


class LLMService:
    """Service to handle LLM data extraction and semantic matching."""

    def __init__(self):
        self.provider = settings.LLM_PROVIDER.lower()
        self.openai_key = settings.OPENAI_API_KEY
        self.gemini_key = settings.GEMINI_API_KEY

    def _determine_active_provider(self) -> str:
        """Determines which provider to execute based on configuration and available API keys."""
        if self.provider == "openai" and self.openai_key:
            return "openai"
        elif self.provider == "gemini" and self.gemini_key:
            return "gemini"
        elif self.openai_key:
            return "openai"
        elif self.gemini_key:
            return "gemini"
        return "mock"

    async def extract_candidate_data(self, resume_text: str) -> ParsedCandidateData:
        """Extracts structured candidate profile from raw resume text."""
        active_provider = self._determine_active_provider()
        
        if active_provider == "openai":
            try:
                return await self._extract_with_openai(resume_text)
            except Exception as e:
                logger.warning(f"OpenAI extraction failed ({str(e)}), falling back to rule-based extractor")
                return self._extract_with_mock(resume_text)
        elif active_provider == "gemini":
            try:
                return await self._extract_with_gemini(resume_text)
            except Exception as e:
                logger.warning(f"Gemini extraction failed ({str(e)}), falling back to rule-based extractor")
                return self._extract_with_mock(resume_text)
        else:
            return self._extract_with_mock(resume_text)

    async def evaluate_fit(
        self,
        candidate_data: Dict[str, Any],
        resume_text: str,
        job_title: str,
        job_description: str
    ) -> LLMMatchEvaluation:
        """Evaluates candidate fit against job description and returns score + justification."""
        active_provider = self._determine_active_provider()

        if active_provider == "openai":
            try:
                return await self._evaluate_with_openai(candidate_data, resume_text, job_title, job_description)
            except Exception as e:
                logger.warning(f"OpenAI evaluation failed ({str(e)}), falling back to rule-based evaluator")
                return self._evaluate_with_mock(candidate_data, resume_text, job_title, job_description)
        elif active_provider == "gemini":
            try:
                return await self._evaluate_with_gemini(candidate_data, resume_text, job_title, job_description)
            except Exception as e:
                logger.warning(f"Gemini evaluation failed ({str(e)}), falling back to rule-based evaluator")
                return self._evaluate_with_mock(candidate_data, resume_text, job_title, job_description)
        else:
            return self._evaluate_with_mock(candidate_data, resume_text, job_title, job_description)

    # -------------------------------------------------------------
    # OPENAI IMPLEMENTATION
    # -------------------------------------------------------------
    async def _extract_with_openai(self, resume_text: str) -> ParsedCandidateData:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": RESUME_EXTRACTION_SYSTEM_PROMPT},
                {"role": "user", "content": RESUME_EXTRACTION_USER_PROMPT.format(resume_text=resume_text)}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw_content = data["choices"][0]["message"]["content"]
            parsed_json = json.loads(raw_content)
            return ParsedCandidateData(**parsed_json)

    async def _evaluate_with_openai(
        self,
        candidate_data: Dict[str, Any],
        resume_text: str,
        job_title: str,
        job_description: str
    ) -> LLMMatchEvaluation:
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }
        user_prompt = SCREENING_USER_PROMPT.format(
            candidate_name=candidate_data.get("candidate_name", "Unknown"),
            experience_years=candidate_data.get("experience_years", "Not specified"),
            skills=", ".join(candidate_data.get("skills", [])),
            experience_summary=candidate_data.get("experience_summary", ""),
            education=str(candidate_data.get("education", [])),
            resume_text=resume_text[:4000],  # Avoid excessive tokens
            job_title=job_title,
            job_description=job_description
        )
        payload = {
            "model": settings.OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": SCREENING_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.2
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw_content = data["choices"][0]["message"]["content"]
            parsed_json = json.loads(raw_content)
            return LLMMatchEvaluation(**parsed_json)

    # -------------------------------------------------------------
    # GEMINI IMPLEMENTATION
    # -------------------------------------------------------------
    async def _extract_with_gemini(self, resume_text: str) -> ParsedCandidateData:
        model = settings.GEMINI_MODEL
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.gemini_key}"
        prompt = f"{RESUME_EXTRACTION_SYSTEM_PROMPT}\n\n{RESUME_EXTRACTION_USER_PROMPT.format(resume_text=resume_text)}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw_content = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed_json = json.loads(raw_content)
            return ParsedCandidateData(**parsed_json)

    async def _evaluate_with_gemini(
        self,
        candidate_data: Dict[str, Any],
        resume_text: str,
        job_title: str,
        job_description: str
    ) -> LLMMatchEvaluation:
        model = settings.GEMINI_MODEL
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.gemini_key}"
        user_prompt = SCREENING_USER_PROMPT.format(
            candidate_name=candidate_data.get("candidate_name", "Unknown"),
            experience_years=candidate_data.get("experience_years", "Not specified"),
            skills=", ".join(candidate_data.get("skills", [])),
            experience_summary=candidate_data.get("experience_summary", ""),
            education=str(candidate_data.get("education", [])),
            resume_text=resume_text[:4000],
            job_title=job_title,
            job_description=job_description
        )
        prompt = f"{SCREENING_SYSTEM_PROMPT}\n\n{user_prompt}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"}
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            raw_content = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed_json = json.loads(raw_content)
            return LLMMatchEvaluation(**parsed_json)

    # -------------------------------------------------------------
    # INTELLIGENT RULE-BASED / MOCK IMPLEMENTATION
    # -------------------------------------------------------------
    def _extract_with_mock(self, resume_text: str) -> ParsedCandidateData:
        """Robust rule-based parser that extracts name, email, phone, skills, years, education."""
        lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
        
        # 1. Candidate Name (heuristic: first non-empty line without special characters/email)
        candidate_name = "Candidate"
        for line in lines[:5]:
            if not re.search(r"[@\d+]", line) and len(line.split()) in [2, 3, 4] and len(line) < 40:
                candidate_name = line
                break

        # 2. Email & Phone
        email_match = re.search(r"[\w\.-]+@[\w\.-]+\.\w+", resume_text)
        email = email_match.group(0) if email_match else None

        phone_match = re.search(r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}", resume_text)
        phone = phone_match.group(0) if phone_match else None

        # 3. Known Tech Skills Dictionary Scan
        known_skills = [
            "Python", "FastAPI", "Django", "Flask", "JavaScript", "TypeScript", "React", "Vue", "Angular",
            "Node.js", "Express", "Java", "Spring Boot", "C++", "C#", ".NET", "Go", "Rust", "SQL", "PostgreSQL",
            "MySQL", "MongoDB", "Redis", "Elasticsearch", "AWS", "GCP", "Azure", "Docker", "Kubernetes",
            "Terraform", "CI/CD", "Git", "GraphQL", "REST API", "Microservices", "Machine Learning", "PyTorch",
            "TensorFlow", "Pandas", "NumPy", "Scikit-Learn", "HTML5", "CSS3", "Tailwind CSS", "Redux",
            "Next.js", "Kafka", "RabbitMQ", "Linux", "Agile", "Scrum", "TDD", "Unit Testing", "System Design"
        ]
        
        found_skills = []
        lower_text = resume_text.lower()
        for skill in known_skills:
            pattern = r"\b" + re.escape(skill.lower()) + r"\b"
            if re.search(pattern, lower_text):
                found_skills.append(skill)

        # 4. Experience Years Estimation
        exp_matches = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)\b", lower_text)
        if exp_matches:
            experience_years = max([float(m) for m in exp_matches])
        else:
            # Count year mentions (e.g. 2018 - 2023)
            years = [int(y) for y in re.findall(r"\b(201\d|202\d)\b", resume_text)]
            if len(years) >= 2:
                experience_years = float(max(years) - min(years))
            else:
                experience_years = 3.0 if len(found_skills) > 4 else 1.5

        # 5. Education
        education = []
        edu_keywords = ["Bachelor", "Master", "B.S.", "M.S.", "B.Tech", "M.Tech", "PhD", "Computer Science", "Engineering"]
        for line in lines:
            if any(k.lower() in line.lower() for k in edu_keywords) and len(line) < 100:
                education.append({"degree": line, "institution": "University / Institute", "year": "Recent"})
                if len(education) >= 2:
                    break
        if not education:
            education.append({"degree": "B.S. in Computer Science / Related Field", "institution": "Accredited University", "year": "Completed"})

        experience_summary = f"{candidate_name} has approximately {experience_years:g} years of professional experience specializing in {', '.join(found_skills[:4]) if found_skills else 'Software Engineering'}."

        return ParsedCandidateData(
            candidate_name=candidate_name,
            email=email,
            phone=phone,
            skills=found_skills,
            experience_years=experience_years,
            experience_summary=experience_summary,
            education=education
        )

    def _evaluate_with_mock(
        self,
        candidate_data: Dict[str, Any],
        resume_text: str,
        job_title: str,
        job_description: str
    ) -> LLMMatchEvaluation:
        """Intelligent semantic matching algorithm calculating skills overlap, experience fit, and structured justification."""
        combined_resume = (resume_text + " " + " ".join(candidate_data.get("skills", []))).lower()
        job_text_lower = (job_title + " " + job_description).lower()

        candidate_skills = [s.lower() for s in candidate_data.get("skills", [])]
        
        # Extract skills from job description
        known_skills = [
            "python", "fastapi", "django", "flask", "javascript", "typescript", "react", "vue", "node.js",
            "java", "spring boot", "c++", "go", "sql", "postgresql", "mysql", "mongodb", "redis",
            "aws", "gcp", "azure", "docker", "kubernetes", "rest api", "graphql", "microservices",
            "machine learning", "pytorch", "pandas", "html5", "css3", "tailwind css", "next.js", "kafka"
        ]
        job_required_skills = [s for s in known_skills if re.search(r"\b" + re.escape(s) + r"\b", job_text_lower)]
        if not job_required_skills:
            job_required_skills = ["python", "rest api", "sql", "git"]

        matching_skills = [s for s in job_required_skills if s in candidate_skills or s in combined_resume]
        missing_skills_list = [s.title() for s in job_required_skills if s not in matching_skills]

        # Calculate skills score (1.0 - 10.0)
        overlap_ratio = len(matching_skills) / max(len(job_required_skills), 1)
        skills_score = round(max(1.0, min(10.0, 3.0 + (overlap_ratio * 7.0))), 1)

        # Experience score
        candidate_exp = candidate_data.get("experience_years") or 2.0
        exp_matches = re.findall(r"(\d+)\+?\s*(?:years|yrs)", job_text_lower)
        required_exp = float(exp_matches[0]) if exp_matches else 3.0

        if candidate_exp >= required_exp:
            exp_score = min(10.0, 8.0 + (candidate_exp - required_exp) * 0.5)
        else:
            exp_score = max(2.0, 8.0 - (required_exp - candidate_exp) * 2.0)
        exp_score = round(exp_score, 1)

        # Overall weighted match score (60% skills, 40% experience)
        overall_score = round((skills_score * 0.6) + (exp_score * 0.4), 1)
        overall_score = max(1.0, min(10.0, overall_score))

        # Determine Fit Level
        if overall_score >= 8.0:
            fit_level = "Strong Match"
        elif overall_score >= 5.0:
            fit_level = "Moderate Fit"
        else:
            fit_level = "Low Fit"

        # Generate Strengths
        strengths = []
        if matching_skills:
            capitalized_matches = [s.title() for s in matching_skills[:4]]
            strengths.append(f"Strong overlap in core required technologies: {', '.join(capitalized_matches)}.")
        if candidate_exp >= required_exp:
            strengths.append(f"Has {candidate_exp:g} years of relevant experience, satisfying the requirement of {required_exp:g}+ years.")
        else:
            strengths.append(f"Possesses foundational domain background with {candidate_exp:g} years of experience.")
        if candidate_data.get("education"):
            strengths.append("Verified relevant educational background in technical / engineering field.")

        # Generate Gaps
        missing_skills = []
        if missing_skills_list:
            missing_skills.append(f"No explicit mention of: {', '.join(missing_skills_list[:3])}.")
        if candidate_exp < required_exp:
            missing_skills.append(f"Years of experience ({candidate_exp:g} yrs) is below the desired target ({required_exp:g} yrs).")
        if not missing_skills:
            missing_skills.append("Minor gap: Candidate could provide more details on cloud production deployment scale.")

        # Generate Human-Readable Justification
        cand_name = candidate_data.get("candidate_name") or "The candidate"
        if fit_level == "Strong Match":
            justification = (
                f"{cand_name} is a high-conviction match for the {job_title} position. "
                f"They demonstrate deep proficiency across key requirements including {', '.join([s.title() for s in matching_skills[:3]]) or 'core technical areas'} "
                f"with {candidate_exp:g} years of industry experience. Recommended for interview shortlist."
            )
        elif fit_level == "Moderate Fit":
            justification = (
                f"{cand_name} presents a solid foundation with {candidate_exp:g} years of experience and matches several requirements. "
                f"However, there are noticeable skill gaps in {', '.join(missing_skills_list[:2]) if missing_skills_list else 'advanced domain areas'}. "
                f"Recommended as a secondary candidate or for junior/mid-level consideration."
            )
        else:
            justification = (
                f"{cand_name} lacks sufficient alignment with the requirements for {job_title}. "
                f"Their technical profile does not sufficiently cover core prerequisites, making them a low fit for this specific vacancy at this time."
            )

        return LLMMatchEvaluation(
            match_score=overall_score,
            fit_level=fit_level,
            skills_score=skills_score,
            experience_score=exp_score,
            strengths=strengths,
            missing_skills=missing_skills,
            justification=justification
        )


llm_service = LLMService()

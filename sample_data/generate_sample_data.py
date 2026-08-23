import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors


def create_pdf(filename: str, title: str, contact: str, summary: str, skills: str, experience: list, education: list):
    doc = SimpleDocTemplate(filename, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1e293b')
    )
    contact_style = ParagraphStyle(
        'DocContact',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=colors.HexColor('#64748b')
    )
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#4338ca'),
        spaceBefore=10,
        spaceAfter=4
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#334155')
    )
    bullet_style = ParagraphStyle(
        'Bullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155'),
        leftIndent=12,
        spaceBefore=2
    )

    story = []

    # Header
    story.append(Paragraph(title, title_style))
    story.append(Paragraph(contact, contact_style))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#cbd5e1'), spaceBefore=4, spaceAfter=8))

    # Summary
    story.append(Paragraph("PROFESSIONAL SUMMARY", section_heading))
    story.append(Paragraph(summary, body_style))
    story.append(Spacer(1, 6))

    # Skills
    story.append(Paragraph("TECHNICAL SKILLS", section_heading))
    story.append(Paragraph(skills, body_style))
    story.append(Spacer(1, 6))

    # Experience
    story.append(Paragraph("PROFESSIONAL EXPERIENCE", section_heading))
    for job in experience:
        story.append(Paragraph(f"<b>{job['role']}</b> | {job['company']} ({job['period']})", body_style))
        for point in job['points']:
            story.append(Paragraph(f"• {point}", bullet_style))
        story.append(Spacer(1, 4))

    # Education
    story.append(Paragraph("EDUCATION", section_heading))
    for edu in education:
        story.append(Paragraph(f"<b>{edu['degree']}</b> - {edu['school']} ({edu['year']})", body_style))

    doc.build(story)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    resumes_dir = os.path.join(base_dir, "resumes")
    jobs_dir = os.path.join(base_dir, "jobs")
    os.makedirs(resumes_dir, exist_ok=True)
    os.makedirs(jobs_dir, exist_ok=True)

    # 1. Senior Backend Engineer - Alex Turner
    alex_data = {
        "title": "Alex Turner",
        "contact": "alex.turner@example.com | (555) 234-5678 | San Francisco, CA | github.com/alexturner",
        "summary": "Senior Software Engineer with 5.5+ years of experience specializing in high-throughput backend services, distributed systems, and RESTful APIs using Python, FastAPI, and PostgreSQL. Proven track record of scaling microservices serving 10M+ daily requests with 99.99% uptime.",
        "skills": "Python, FastAPI, Django, Flask, PostgreSQL, Redis, Docker, Kubernetes, AWS, Microservices, REST API, Git, CI/CD, Linux",
        "experience": [
            {
                "role": "Lead Backend Engineer",
                "company": "CloudScale Tech",
                "period": "2021 - Present",
                "points": [
                    "Designed and maintained 15+ microservices with FastAPI and PostgreSQL handling 2,000 req/sec.",
                    "Optimized query execution plans and Redis caching, reducing p99 API latency by 45%.",
                    "Implemented automated CI/CD pipelines with Docker and GitHub Actions."
                ]
            },
            {
                "role": "Software Engineer",
                "company": "Nexus Solutions",
                "period": "2018 - 2021",
                "points": [
                    "Developed backend REST endpoints using Python and Flask.",
                    "Integrated third-party payment gateways and webhook handling."
                ]
            }
        ],
        "education": [
            {"degree": "B.S. in Computer Science", "school": "University of California, Berkeley", "year": "2018"}
        ]
    }

    # 2. Frontend Developer - Priya Patel
    priya_data = {
        "title": "Priya Patel",
        "contact": "priya.patel@example.com | (555) 876-5432 | Austin, TX | github.com/priyapatel",
        "summary": "Creative and detail-oriented Frontend Developer with 3.5 years of experience building modern, accessible, and responsive user interfaces with React, TypeScript, Tailwind CSS, and Next.js.",
        "skills": "React, TypeScript, JavaScript, Next.js, HTML5, CSS3, Tailwind CSS, Redux, REST API, Git, Webpack, Vite",
        "experience": [
            {
                "role": "Frontend Developer",
                "company": "PixelCraft Studio",
                "period": "2021 - Present",
                "points": [
                    "Built interactive customer dashboards and analytics portals with React and TypeScript.",
                    "Implemented sleek, mobile-first design systems using Tailwind CSS.",
                    "Collaborated with backend team to consume RESTful APIs and handle asynchronous states."
                ]
            },
            {
                "role": "Junior Web Developer",
                "company": "InnovateX",
                "period": "2020 - 2021",
                "points": [
                    "Developed client websites using modern HTML5, CSS3, JavaScript, and React."
                ]
            }
        ],
        "education": [
            {"degree": "B.S. in Software Engineering", "school": "University of Texas at Austin", "year": "2020"}
        ]
    }

    # 3. Junior Data Scientist - Jordan Lee
    jordan_data = {
        "title": "Jordan Lee",
        "contact": "jordan.lee@example.com | (555) 432-1098 | Seattle, WA | github.com/jordanlee",
        "summary": "Aspiring Data Scientist and ML Practitioner with 1.5 years of experience in statistical data analysis, Python scripting, machine learning modeling, and data visualization.",
        "skills": "Python, Pandas, NumPy, Scikit-Learn, PyTorch, SQL, Machine Learning, Matplotlib, Jupyter Notebooks, Git",
        "experience": [
            {
                "role": "Junior Data Scientist",
                "company": "DataSphere Analytics",
                "period": "2023 - Present",
                "points": [
                    "Cleaned and preprocessed structured and tabular datasets using Python and Pandas.",
                    "Built predictive regression and classification models using Scikit-Learn.",
                    "Generated exploratory data visualization dashboards for cross-functional stakeholders."
                ]
            }
        ],
        "education": [
            {"degree": "B.S. in Data Science & Statistics", "school": "University of Washington", "year": "2023"}
        ]
    }

    candidates = [
        ("alex_turner_senior_backend", alex_data),
        ("priya_patel_frontend_dev", priya_data),
        ("jordan_lee_junior_data_scientist", jordan_data)
    ]

    for name, cdata in candidates:
        pdf_path = os.path.join(resumes_dir, f"{name}.pdf")
        txt_path = os.path.join(resumes_dir, f"{name}.txt")

        # Generate PDF
        create_pdf(
            pdf_path,
            cdata["title"],
            cdata["contact"],
            cdata["summary"],
            cdata["skills"],
            cdata["experience"],
            cdata["education"]
        )

        # Generate Plain TXT
        txt_content = f"{cdata['title']}\n{cdata['contact']}\n\nPROFESSIONAL SUMMARY\n{cdata['summary']}\n\nTECHNICAL SKILLS\n{cdata['skills']}\n\nEXPERIENCE\n"
        for exp in cdata["experience"]:
            txt_content += f"{exp['role']} | {exp['company']} ({exp['period']})\n"
            for pt in exp["points"]:
                txt_content += f"- {pt}\n"
        txt_content += "\nEDUCATION\n"
        for edu in cdata["education"]:
            txt_content += f"{edu['degree']} - {edu['school']} ({edu['year']})\n"

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(txt_content)

    # Generate Sample Job Descriptions
    job_backend = """Senior Backend Engineer (Python & FastAPI)
Department: Core Engineering
Experience: 4.0+ Years

About the Role:
We are looking for a Senior Backend Engineer to design and build scalable microservices and APIs.

Responsibilities:
- Design, build, and maintain high-performance RESTful APIs using Python, FastAPI, and SQLAlchemy.
- Architect and optimize PostgreSQL databases, query execution, and caching layers (Redis).
- Containerize and deploy services using Docker and CI/CD pipelines.
- Collaborate with frontend engineers to integrate cleanly with web applications.

Requirements:
- 4+ years of backend software development experience.
- Strong proficiency in Python and FastAPI / Django.
- Experience with relational databases (PostgreSQL), Docker, and REST API design.
- Nice to have: Kubernetes, AWS, GraphQL, Distributed Systems."""

    job_frontend = """Frontend Developer (React & TypeScript)
Department: Web Experience
Experience: 2.5+ Years

About the Role:
We are seeking a talented Frontend Developer proficient in React, TypeScript, and modern UI libraries.

Responsibilities:
- Build interactive, accessible web applications with React and TypeScript.
- Implement responsive design systems using Tailwind CSS.
- Consume backend RESTful APIs and optimize frontend state management.

Requirements:
- 2.5+ years experience building interactive web applications with React and TypeScript.
- Solid grasp of state management, responsive CSS with Tailwind CSS, and REST API integration.
- Passion for UX/UI details and clean frontend architecture."""

    with open(os.path.join(jobs_dir, "senior_backend_engineer.txt"), "w", encoding="utf-8") as f:
        f.write(job_backend)

    with open(os.path.join(jobs_dir, "frontend_react_developer.txt"), "w", encoding="utf-8") as f:
        f.write(job_frontend)

    print("Sample data generated successfully in sample_data/")


if __name__ == "__main__":
    main()

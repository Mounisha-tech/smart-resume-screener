import os
import pytest
from backend.app.services.parser_service import parser_service


def test_clean_text():
    raw = "  Hello   world!  \n\n\n\n  Python developer \t\t with skills   "
    cleaned = parser_service.clean_text(raw)
    assert "Hello world!" in cleaned
    assert "Python developer with skills" in cleaned
    assert "\n\n\n" not in cleaned


def test_extract_from_txt():
    sample_text = "Jane Doe\nSoftware Engineer\nPython, FastAPI, SQL\n3 years experience"
    extracted = parser_service.extract_from_txt(sample_text.encode("utf-8"))
    assert "Jane Doe" in extracted
    assert "FastAPI" in extracted
    assert "3 years experience" in extracted


def test_extract_from_pdf():
    pdf_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "sample_data",
        "resumes",
        "alex_turner_senior_backend.pdf"
    )
    if os.path.exists(pdf_path):
        extracted = parser_service.extract_from_pdf(pdf_path)
        assert "Alex Turner" in extracted
        assert "FastAPI" in extracted
        assert len(extracted) > 100


def test_parse_file_delegation():
    txt_content = b"Candidate Name\nSkills: React, TypeScript"
    result = parser_service.parse_file("resume.txt", txt_content)
    assert "Candidate Name" in result
    assert "TypeScript" in result

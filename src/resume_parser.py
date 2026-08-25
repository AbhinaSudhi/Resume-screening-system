"""
resume_parser.py
------------------
Extracts raw text from a resume file (.pdf, .docx, or .txt) and splits it
into rough sections (summary, skills, experience, education) using
header-line detection. Section splitting is heuristic (resumes have no fixed
schema) but works well for standard chronological resume formats.
"""

import re
import os
from pypdf import PdfReader
import docx

SECTION_HEADERS = {
    "summary": ["summary", "objective", "profile"],
    "skills": ["skills", "technical skills", "core competencies"],
    "experience": ["experience", "work experience", "employment history", "professional experience"],
    "education": ["education", "academic background"],
}


def extract_text(file_path: str) -> str:
    """Extract raw text from a resume file. Supports .pdf, .docx, .txt."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        reader = PdfReader(file_path)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    elif ext == ".docx":
        d = docx.Document(file_path)
        return "\n".join(p.text for p in d.paragraphs)

    elif ext == ".txt":
        with open(file_path, "r", errors="ignore") as f:
            return f.read()

    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: .pdf, .docx, .txt")


def split_into_sections(text: str) -> dict:
    """Split resume text into sections based on header-line detection.
    Returns a dict with keys: summary, skills, experience, education, other.
    Any text before the first recognized header goes into 'header' (name/
    contact info)."""
    lines = [ln.strip() for ln in text.split("\n")]
    sections = {"header": [], "summary": [], "skills": [], "experience": [], "education": [], "other": []}
    current = "header"

    for line in lines:
        matched = None
        stripped_lower = line.strip().lower().rstrip(":")
        for section_name, headers in SECTION_HEADERS.items():
            if stripped_lower in headers:
                matched = section_name
                break
        if matched:
            current = matched
            continue
        sections[current].append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items()}


def parse_resume(file_path: str) -> dict:
    """Full parse: extract text + sections + basic contact info."""
    raw_text = extract_text(file_path)
    sections = split_into_sections(raw_text)

    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", raw_text)
    phone_match = re.search(r"(\+?\d[\d\-\s()]{7,}\d)", raw_text)

    name = ""
    for line in sections["header"].split("\n"):
        if line.strip() and "@" not in line and not re.search(r"\d{3}", line):
            name = line.strip()
            break

    return {
        "file": os.path.basename(file_path),
        "raw_text": raw_text,
        "name": name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0) if phone_match else None,
        "sections": sections,
    }


if __name__ == "__main__":
    import glob
    sample = glob.glob("data/resumes/*")[0]
    parsed = parse_resume(sample)
    print("File:", parsed["file"])
    print("Name:", parsed["name"])
    print("Email:", parsed["email"])
    print("\nSKILLS SECTION:\n", parsed["sections"]["skills"])
    print("\nEXPERIENCE SECTION (first 300 chars):\n", parsed["sections"]["experience"][:300])

"""
skill_extractor.py
---------------------
Extracts a structured skill set from resume or job-description text using
keyword matching against a curated skills taxonomy (data/skills_taxonomy.json).

Keyword matching (rather than a trained NER model) was chosen deliberately:
it's fully deterministic, requires no internet download of pretrained
language models, and is easy to audit/extend by editing the taxonomy JSON --
a common, practical approach for domain-specific entity extraction when a
controlled vocabulary exists (as it does for tech/business skills).
"""

import json
import re
import os

_MODULE_DIR = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_TAXONOMY_PATH = os.path.join(_MODULE_DIR, "..", "data", "skills_taxonomy.json")


def load_taxonomy(path=None):
    if path is None:
        path = _DEFAULT_TAXONOMY_PATH
    with open(path) as f:
        taxonomy = json.load(f)
    # flatten to a single skill -> category lookup, longest-skill-first so
    # multi-word skills (e.g. "Machine Learning") are matched before any
    # shorter substrings could cause false positives.
    flat = {}
    for category, skills in taxonomy.items():
        for skill in skills:
            flat[skill] = category
    return flat


_TAXONOMY_CACHE = None


def get_taxonomy():
    global _TAXONOMY_CACHE
    if _TAXONOMY_CACHE is None:
        _TAXONOMY_CACHE = load_taxonomy()
    return _TAXONOMY_CACHE


def extract_skills(text: str, taxonomy: dict = None) -> list:
    """Return the list of taxonomy skills found in `text`, matched as whole
    words/phrases (case-insensitive), longest phrases first to avoid partial
    overlaps (e.g. matching 'Java' inside 'JavaScript')."""
    if taxonomy is None:
        taxonomy = get_taxonomy()

    text_lower = text.lower()
    found = []
    # sort longest-first so multi-word / longer skills are checked before
    # shorter ones that might be substrings of them
    for skill in sorted(taxonomy.keys(), key=len, reverse=True):
        pattern = r"(?<![a-zA-Z0-9+#])" + re.escape(skill.lower()) + r"(?![a-zA-Z0-9+#])"
        if re.search(pattern, text_lower):
            found.append(skill)

    return found


def extract_years_experience(text: str) -> int:
    """Best-effort extraction of stated years of experience, e.g.
    '5+ years of experience', '3 years experience', or '7 years solving...'."""
    text_lower = text.lower()

    # Prefer an explicit "X years ... experience" phrase when present.
    match = re.search(r"(\d{1,2})\+?\s*years?\s*(of)?\s*(experience|exp)", text_lower)
    if match:
        return int(match.group(1))

    # Fall back to any 1-2 digit number immediately followed by "year(s)"
    # (e.g. "7 years solving complex problems") -- capped at 2 digits so we
    # don't accidentally match 4-digit calendar years like "2019".
    match = re.search(r"\b(\d{1,2})\+?\s*years?\b", text_lower)
    if match:
        return int(match.group(1))

    return None


def extract_education_level(text: str) -> str:
    text_lower = text.lower()
    if "phd" in text_lower or "doctorate" in text_lower:
        return "PhD"
    if "master" in text_lower or "mba" in text_lower or "m.s." in text_lower:
        return "Master's"
    if "bachelor" in text_lower or "b.s." in text_lower or "b.e." in text_lower:
        return "Bachelor's"
    return None


def build_skill_profile(text: str) -> dict:
    """Convenience wrapper combining skill extraction, experience, and
    education level into one profile dict. Used for both resumes and job
    descriptions."""
    taxonomy = get_taxonomy()
    skills = extract_skills(text, taxonomy)
    return {
        "skills": skills,
        "skill_categories": sorted({taxonomy[s] for s in skills}),
        "years_experience": extract_years_experience(text),
        "education_level": extract_education_level(text),
    }


if __name__ == "__main__":
    from resume_parser import parse_resume
    import glob

    sample = glob.glob("data/resumes/*.txt")[0]
    parsed = parse_resume(sample)
    profile = build_skill_profile(parsed["raw_text"])

    print("File:", parsed["file"])
    print("Extracted skills:", profile["skills"])
    print("Skill categories:", profile["skill_categories"])
    print("Years experience (stated):", profile["years_experience"])
    print("Education level:", profile["education_level"])

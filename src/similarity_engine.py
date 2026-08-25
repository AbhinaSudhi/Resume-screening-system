"""
similarity_engine.py
----------------------
Computes a match score between a resume and a job description by combining
two complementary signals:

  1. Text similarity: TF-IDF cosine similarity over the full resume text vs.
     the job description text -- captures overall vocabulary/context overlap
     (responsibilities, domain terms, phrasing) beyond just a skills list.

  2. Skill overlap: Jaccard-style overlap between the *extracted* skill sets
     of the resume and the job's required skills -- a more precise, harder
     signal that specifically rewards having the skills the job asks for
     (and isn't diluted by unrelated resume text the way pure TF-IDF can be).

The two are combined with configurable weights (default 40% text similarity,
60% skill overlap) into one composite match score in [0, 1].
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skill_extractor import extract_skills, get_taxonomy


def text_similarity(resume_text: str, jd_text: str) -> float:
    """TF-IDF cosine similarity between one resume and one job description."""
    vectorizer = TfidfVectorizer(stop_words="english", max_features=2000)
    try:
        matrix = vectorizer.fit_transform([resume_text, jd_text])
    except ValueError:
        return 0.0  # empty vocabulary (e.g. very short/empty text)
    sim = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return float(sim)


def skill_overlap_score(resume_skills: list, required_skills: list) -> dict:
    """Fraction of the job's required skills that the candidate has, plus
    the matched/missing skill lists for transparency in the UI."""
    resume_set = set(resume_skills)
    required_set = set(required_skills)

    if not required_set:
        return {"score": 0.0, "matched": [], "missing": []}

    matched = sorted(resume_set & required_set)
    missing = sorted(required_set - resume_set)
    score = len(matched) / len(required_set)

    return {"score": score, "matched": matched, "missing": missing}


def compute_match(resume_text: str, resume_skills: list, jd_text: str, required_skills: list,
                   text_weight: float = 0.4, skill_weight: float = 0.6) -> dict:
    """Combine text similarity and skill overlap into one composite score."""
    t_sim = text_similarity(resume_text, jd_text)
    overlap = skill_overlap_score(resume_skills, required_skills)

    composite = text_weight * t_sim + skill_weight * overlap["score"]

    return {
        "composite_score": round(composite, 4),
        "text_similarity": round(t_sim, 4),
        "skill_overlap_score": round(overlap["score"], 4),
        "matched_skills": overlap["matched"],
        "missing_skills": overlap["missing"],
    }


if __name__ == "__main__":
    from resume_parser import parse_resume
    from skill_extractor import build_skill_profile
    import glob
    import csv

    resume_path = glob.glob("data/resumes/*.txt")[0]
    parsed = parse_resume(resume_path)
    profile = build_skill_profile(parsed["raw_text"])

    with open("data/job_descriptions/job_descriptions.csv") as f:
        job = next(csv.DictReader(f))

    required = [s.strip() for s in job["required_skills"].split(";")]
    result = compute_match(parsed["raw_text"], profile["skills"], job["description"], required)

    print("Resume:", parsed["file"])
    print("Job:", job["title"])
    print(result)

"""
ranking.py
-----------
Ties together resume_parser, skill_extractor, and similarity_engine into two
directions of recommendation:

  rank_candidates_for_job(job, resume_folder) -> ranked list of candidates
      "Given this job, who are the best-matching candidates?" (recruiter view)

  rank_jobs_for_resume(resume_path, jobs) -> ranked list of jobs
      "Given this candidate, which open roles fit them best?" (candidate view)
"""

import glob
import os

from resume_parser import parse_resume
from skill_extractor import build_skill_profile
from similarity_engine import compute_match


def load_and_profile_resumes(resume_folder: str) -> list:
    """Parse every resume in a folder and build a skill profile for each."""
    profiles = []
    for path in sorted(glob.glob(os.path.join(resume_folder, "*"))):
        if os.path.splitext(path)[1].lower() not in (".pdf", ".docx", ".txt"):
            continue
        try:
            parsed = parse_resume(path)
        except Exception as e:
            print(f"Skipping {path}: could not parse ({e})")
            continue
        profile = build_skill_profile(parsed["raw_text"])
        profiles.append({**parsed, **profile})
    return profiles


def rank_candidates_for_job(job: dict, resume_folder: str = "data/resumes", top_k: int = None) -> list:
    """job: dict with keys 'description' and 'required_skills' (list[str]).
    Returns candidates sorted by composite match score, descending."""
    required_skills = job["required_skills"]
    if isinstance(required_skills, str):
        required_skills = [s.strip() for s in required_skills.split(";") if s.strip()]

    profiles = load_and_profile_resumes(resume_folder)
    results = []
    for p in profiles:
        match = compute_match(p["raw_text"], p["skills"], job["description"], required_skills)
        results.append({
            "candidate_name": p["name"] or p["file"],
            "file": p["file"],
            "email": p["email"],
            "years_experience_stated": p["years_experience"],
            "education_level": p["education_level"],
            "candidate_skills": p["skills"],
            **match,
        })

    results.sort(key=lambda r: r["composite_score"], reverse=True)
    return results[:top_k] if top_k else results


def rank_jobs_for_resume(resume_path: str, jobs: list, top_k: int = None) -> list:
    """jobs: list of dicts, each with 'title', 'description', 'required_skills'
    (list[str] or ';'-separated string). Returns jobs sorted by composite
    match score, descending, for the given resume."""
    parsed = parse_resume(resume_path)
    profile = build_skill_profile(parsed["raw_text"])

    results = []
    for job in jobs:
        required_skills = job["required_skills"]
        if isinstance(required_skills, str):
            required_skills = [s.strip() for s in required_skills.split(";") if s.strip()]

        match = compute_match(parsed["raw_text"], profile["skills"], job["description"], required_skills)
        results.append({
            "job_title": job.get("title"),
            "role_category": job.get("role_category"),
            **match,
        })

    results.sort(key=lambda r: r["composite_score"], reverse=True)
    return results[:top_k] if top_k else results


if __name__ == "__main__":
    import csv

    with open("data/job_descriptions/job_descriptions.csv") as f:
        jobs = list(csv.DictReader(f))

    job = jobs[0]
    print(f"Ranking candidates for: {job['title']} ({job['role_category']})\n")
    ranked = rank_candidates_for_job(job, top_k=5)
    for i, r in enumerate(ranked, 1):
        print(f"{i}. {r['candidate_name']:25s} score={r['composite_score']:.3f}  "
              f"matched={r['matched_skills']}")

"""
app.py
------
Flask application for the Resume Screening & Candidate Recommendation System.

Two modes, both served from one page:
  1. Recruiter mode: paste/upload a job description -> get the demo resume
     pool ranked by match score, with matched/missing skills shown.
  2. Candidate mode: upload a single resume -> get the demo job pool ranked
     by fit, so a candidate can see which roles suit them best.

Also exposes a JSON REST API:
  POST /api/rank_candidates   { "job_description": str, "required_skills": [str] }
  POST /api/rank_jobs         (multipart file upload: "resume")
"""

import os
import sys
import csv
import tempfile

from flask import Flask, request, jsonify, render_template

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))
from resume_parser import parse_resume  # noqa: E402
from skill_extractor import build_skill_profile, extract_skills  # noqa: E402
from ranking import rank_candidates_for_job, rank_jobs_for_resume  # noqa: E402

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESUME_DIR = os.path.join(BASE_DIR, "data", "resumes")
JOBS_CSV = os.path.join(BASE_DIR, "data", "job_descriptions", "job_descriptions.csv")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB upload cap


def load_demo_jobs():
    with open(JOBS_CSV) as f:
        return list(csv.DictReader(f))


@app.route("/")
def index():
    jobs = load_demo_jobs()
    return render_template("index.html", jobs=jobs)


@app.route("/api/rank_candidates", methods=["POST"])
def api_rank_candidates():
    data = request.get_json(silent=True) or {}
    jd_text = (data.get("job_description") or "").strip()

    if not jd_text or len(jd_text.split()) < 5:
        return jsonify({"error": "Please provide a job description of at least a few words."}), 400

    required_skills = data.get("required_skills")
    if not required_skills:
        # auto-extract required skills from the JD text itself if not supplied
        required_skills = extract_skills(jd_text)

    job = {"description": jd_text, "required_skills": required_skills}
    ranked = rank_candidates_for_job(job, resume_folder=RESUME_DIR)

    return jsonify({"required_skills_used": required_skills, "candidates": ranked})


@app.route("/api/rank_jobs", methods=["POST"])
def api_rank_jobs():
    if "resume" not in request.files:
        return jsonify({"error": "Please upload a resume file (.pdf, .docx, or .txt)."}), 400

    file = request.files["resume"]
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in (".pdf", ".docx", ".txt"):
        return jsonify({"error": "Unsupported file type. Use .pdf, .docx, or .txt."}), 400

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        file.save(tmp.name)
        tmp_path = tmp.name

    try:
        jobs = load_demo_jobs()
        ranked = rank_jobs_for_resume(tmp_path, jobs)
        parsed = parse_resume(tmp_path)
        profile = build_skill_profile(parsed["raw_text"])
    finally:
        os.remove(tmp_path)

    return jsonify({
        "candidate_name": parsed["name"],
        "extracted_skills": profile["skills"],
        "years_experience_stated": profile["years_experience"],
        "education_level": profile["education_level"],
        "ranked_jobs": ranked,
    })


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port, debug=False)

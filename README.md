# 🧑‍💼 Resume Screening & Candidate Recommendation System — AI/ML Internship Capstone

An end-to-end NLP application that parses resumes, extracts candidate skills,
compares them against job descriptions, and ranks/recommends matches in
**both directions**: best candidates for a job (recruiter view), and best
jobs for a candidate (candidate view).

## Results at a glance

- **40 demo resumes** across 5 roles (Data Scientist, Backend Engineer,
  Frontend Engineer, Product Manager, DevOps Engineer), in `.txt`, `.docx`,
  and `.pdf` formats — all three parsed successfully end-to-end.
- **10 demo job descriptions**, 2 per role.
- **Validation check** (see notebook, section 8): candidates from the same
  role category as a job score **~0.147** average composite match vs.
  **~0.069** for candidates from unrelated roles — roughly **2x higher**,
  confirming the ranking signal is discriminative rather than noise.

## ⚠️ About the demo dataset

This project was built in an **offline sandbox with no internet access**, so
it ships with a procedurally generated demo dataset
(`data/generate_demo_dataset.py`) instead of a downloaded corpus like
Kaggle's "Resume Dataset". Resumes are built from realistic building blocks
(skills drawn from `data/skills_taxonomy.json`, plausible experience bullet
points, varying seniority) with intentionally imperfect skill-to-role
alignment, so ranking isn't trivially easy.

**To use real resumes**: just drop `.pdf`, `.docx`, or `.txt` files into
`data/resumes/` — `resume_parser.py` already handles all three formats.
**To use real job postings**: add rows to
`data/job_descriptions/job_descriptions.csv` with the same columns
(`title`, `role_category`, `required_skills`, `description`, etc.).

## Project structure

```
resume-screening-system/
├── data/
│   ├── skills_taxonomy.json          # curated skill vocabulary (~150 skills, 9 categories)
│   ├── generate_demo_dataset.py      # synthetic resume + job generator
│   ├── make_sample_formats.py        # converts a few resumes to .docx/.pdf
│   ├── resumes_manifest.csv          # ground-truth labels for the demo resumes
│   ├── resumes/                      # 40 demo resumes (.txt/.docx/.pdf)
│   └── job_descriptions/
│       └── job_descriptions.csv      # 10 demo job postings
├── src/
│   ├── resume_parser.py              # PDF/DOCX/TXT text + section extraction
│   ├── skill_extractor.py            # keyword-based skill/experience/education extraction
│   ├── similarity_engine.py          # TF-IDF + skill-overlap match scoring
│   └── ranking.py                    # bidirectional ranking/recommendation engine
├── app/
│   ├── app.py                        # Flask UI + REST API
│   └── templates/index.html          # two-tab UI (recruiter / candidate view)
├── notebooks/
│   └── Capstone_Resume_Screening.ipynb   # full pipeline walkthrough + validation
├── reports/                          # project documentation (PDF)
├── Dockerfile
├── requirements.txt
└── README.md
```

## How it works

1. **Resume parsing** (`src/resume_parser.py`): extracts raw text from PDF
   (via `pypdf`), DOCX (via `python-docx`), or TXT files behind one shared
   interface, then splits it into rough sections (summary, skills,
   experience, education) using header-line detection, plus regex-based
   name/email/phone extraction.
2. **Skill extraction / NLP** (`src/skill_extractor.py`): matches resume and
   job-description text against a curated skills taxonomy
   (`data/skills_taxonomy.json`) — deterministic, auditable, and requires no
   internet download of a pretrained NER model. Also extracts stated years
   of experience and education level via regex.
3. **Similarity analysis** (`src/similarity_engine.py`): combines two
   signals into one composite score — **TF-IDF cosine similarity** (40%
   weight) over the full text for overall context/vocabulary overlap, and
   **skill-set overlap** (60% weight) against the job's specific required
   skills, for a precise, harder-to-game signal.
4. **Candidate ranking / recommendation engine** (`src/ranking.py`):
   - `rank_candidates_for_job(job, resume_folder)` — "who are the best
     candidates for this job?" (recruiter view)
   - `rank_jobs_for_resume(resume_path, jobs)` — "which open roles fit this
     candidate best?" (candidate view)
5. **Web application** (`app/app.py`): a Flask app serving a two-tab browser
   UI plus a JSON REST API for both ranking directions.

## Getting started

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate the demo dataset (resumes + job descriptions)
python data/generate_demo_dataset.py
python data/make_sample_formats.py   # converts a few resumes to .docx/.pdf

# 3. Run the web app
cd app && python app.py
# open http://localhost:5001
```

Or explore the whole pipeline interactively in
`notebooks/Capstone_Resume_Screening.ipynb`.

### Using the web app

- **"Find candidates for a job" tab**: pick one of the 10 demo jobs from the
  dropdown (or paste your own description), click **Rank Candidates**, and
  see the top-matching resumes with their composite score and
  matched/missing skills.
- **"Find jobs for my resume" tab**: upload a `.pdf`, `.docx`, or `.txt`
  resume and click **Find Matching Jobs** to see which of the 10 demo roles
  fit best.

### API usage

```bash
# Rank candidates for a job description
curl -X POST http://localhost:5001/api/rank_candidates \
  -H "Content-Type: application/json" \
  -d '{"job_description": "Hiring a Data Scientist with Python, Machine Learning, TensorFlow, SQL.", "required_skills": ["Python", "Machine Learning", "TensorFlow", "SQL"]}'

# Rank jobs for an uploaded resume
curl -X POST http://localhost:5001/api/rank_jobs \
  -F "resume=@/path/to/resume.pdf"
```

## Deployment

**Docker:**
```bash
docker build -t resume-screening-system .
docker run -p 5001:5001 resume-screening-system
```

**Render / Railway / Heroku-style platforms:** point the build at this repo,
set the start command to
`gunicorn --chdir app --bind 0.0.0.0:$PORT app:app`, and make sure
`python data/generate_demo_dataset.py && python data/make_sample_formats.py`
runs once during build (or commit the `data/resumes/` folder and skip
regeneration).

## Tech stack

Python · pandas · scikit-learn (TF-IDF, cosine similarity) · pypdf ·
python-docx · Flask · Docker.

## Limitations & next steps

- The bundled dataset is synthetic; real resumes and job postings will have
  messier formatting, inconsistent section headers, and more varied
  phrasing. Swap in a real corpus per the note above before production use.
- Skill extraction is keyword-based against a fixed taxonomy — it won't
  catch skills phrased in ways not in the taxonomy (e.g. abbreviations,
  new tools). Extending `skills_taxonomy.json` is the quickest fix; a
  trained NER model is a further option.
- Ranking uses TF-IDF + skill overlap, not semantic embeddings — it won't
  recognize that "built ML models" and "developed predictive algorithms"
  mean roughly the same thing. Adding sentence-embedding similarity as a
  third signal is the natural next step.
- This tool is a **screening aid**, not an automated hiring decision-maker.
  Composite scores should support human review, not replace it — and any
  production deployment should be audited for fairness/bias before use in
  real hiring decisions.

## License

MIT — for educational/internship use.

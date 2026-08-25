# models/

This project doesn't ship pre-trained model weights, by design:

- **Skill extraction** is deterministic keyword matching against
  `data/skills_taxonomy.json` — no model to train.
- **Similarity scoring** uses TF-IDF, which is fit fresh on each
  resume/job-description pair at comparison time (see
  `src/similarity_engine.py`) rather than a model trained once and reused.

If you extend this project with a trained component (e.g. a fine-tuned NER
model for skill extraction, or a supervised ranking model trained on
recruiter feedback/labels), save its artifacts here and load them in
`app/app.py` the same way `src/skill_extractor.py` loads the taxonomy JSON.

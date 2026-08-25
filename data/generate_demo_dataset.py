"""
generate_demo_dataset.py
-------------------------
Builds a demo dataset of synthetic resumes (as .txt files, one per candidate)
and job descriptions (as a CSV) spanning several common roles: Data Scientist,
Backend Engineer, Frontend Engineer, Product Manager, and DevOps Engineer.

WHY SYNTHETIC? This project was built in an offline sandbox with no internet
access, so real-world resume datasets (e.g. Kaggle's "Resume Dataset") could
not be downloaded. This generator builds resumes from realistic building
blocks (skills drawn from data/skills_taxonomy.json, plausible experience
bullet points, varying seniority levels) with intentionally imperfect
skill-to-role alignment, so ranking/matching isn't trivial. Swap in a real,
downloaded resume corpus by dropping .pdf/.docx/.txt files into
data/resumes/ -- resume_parser.py handles all three formats already.
"""

import json
import random

random.seed(42)

with open("data/skills_taxonomy.json") as f:
    TAXONOMY = json.load(f)

FIRST_NAMES = ["Alex", "Jordan", "Taylor", "Morgan", "Casey", "Riley", "Jamie",
               "Avery", "Priya", "Wei", "Fatima", "Diego", "Sofia", "Liam",
               "Noah", "Emma", "Olivia", "Ethan", "Ananya", "Kwame"]
LAST_NAMES = ["Smith", "Johnson", "Lee", "Patel", "Garcia", "Kim", "Chen",
              "Brown", "Nguyen", "Khan", "Rossi", "Silva", "Muller", "Ivanov",
              "Okafor", "Sato", "Dubois", "Andersen", "Costa", "Ali"]

UNIVERSITIES = ["State University", "Tech Institute of Technology",
                "National University", "City College", "Metropolitan University"]

DEGREES = ["Bachelor of Science in Computer Science", "Master of Science in Data Science",
           "Bachelor of Engineering in Software Engineering", "Master of Business Administration",
           "Bachelor of Science in Information Technology", "Master of Science in Computer Science"]

COMPANIES = ["Nova Systems", "BrightPath Analytics", "Meridian Software", "Vertex Cloud",
             "Lumen Digital", "Cascade Technologies", "Northbeam Inc.", "Pixel Forge",
             "Ironclad Solutions", "Riverstone Labs"]

# Role profiles: which taxonomy categories to draw "core" skills from, plus a
# role title pool and bullet-point templates.
ROLE_PROFILES = {
    "Data Scientist": {
        "core_categories": ["data_ml", "programming_languages"],
        "peripheral_categories": ["databases", "cloud_devops"],
        "titles": ["Data Scientist", "Junior Data Scientist", "Senior Data Scientist", "ML Engineer"],
        "bullets": [
            "Built and deployed {skill} models to improve prediction accuracy by {num}%",
            "Analyzed large datasets using {skill} to uncover actionable business insights",
            "Collaborated with cross-functional teams to integrate {skill} pipelines into production",
            "Presented findings from {skill}-based analysis to senior stakeholders",
        ],
    },
    "Backend Engineer": {
        "core_categories": ["programming_languages", "web_frameworks", "databases"],
        "peripheral_categories": ["cloud_devops"],
        "titles": ["Backend Engineer", "Software Engineer", "Senior Backend Developer", "API Engineer"],
        "bullets": [
            "Designed and maintained RESTful services using {skill}, serving {num}K+ daily requests",
            "Optimized {skill} database queries, reducing average latency by {num}%",
            "Led migration of legacy services to a {skill}-based microservices architecture",
            "Wrote unit and integration tests to maintain {num}%+ code coverage using {skill}",
        ],
    },
    "Frontend Engineer": {
        "core_categories": ["web_frameworks", "programming_languages", "design"],
        "peripheral_categories": ["cloud_devops"],
        "titles": ["Frontend Engineer", "UI Developer", "Senior Frontend Developer", "Web Developer"],
        "bullets": [
            "Built responsive user interfaces with {skill}, improving page load speed by {num}%",
            "Collaborated with designers to implement pixel-perfect layouts using {skill}",
            "Refactored legacy components into reusable {skill} modules",
            "Conducted usability testing and iterated on {skill}-based prototypes",
        ],
    },
    "Product Manager": {
        "core_categories": ["project_management", "business_soft_skills"],
        "peripheral_categories": ["data_ml"],
        "titles": ["Product Manager", "Associate Product Manager", "Senior Product Manager", "Product Owner"],
        "bullets": [
            "Defined product roadmap and prioritized features using {skill} methodology",
            "Led cross-functional teams through {skill} ceremonies to ship features on time",
            "Conducted market research and {skill} to inform product strategy",
            "Partnered with engineering and design using {skill} to launch {num} product releases",
        ],
    },
    "DevOps Engineer": {
        "core_categories": ["cloud_devops", "programming_languages"],
        "peripheral_categories": ["databases"],
        "titles": ["DevOps Engineer", "Site Reliability Engineer", "Cloud Engineer", "Infrastructure Engineer"],
        "bullets": [
            "Automated deployment pipelines using {skill}, cutting release time by {num}%",
            "Managed containerized workloads on {skill}, improving system uptime to {num}.9%",
            "Implemented infrastructure-as-code practices using {skill}",
            "Monitored production systems and resolved incidents using {skill}-based tooling",
        ],
    },
}

SUMMARY_TEMPLATES = [
    "{years}+ years of experience in {role_lower}, passionate about building scalable, high-quality solutions.",
    "Results-driven {role_title} with {years} years of experience delivering impactful projects.",
    "{role_title} with a track record of {years} years solving complex problems across fast-paced teams.",
]


def pick_skills(role, n_core=6, n_peripheral=2):
    profile = ROLE_PROFILES[role]
    core_pool = []
    for cat in profile["core_categories"]:
        core_pool.extend(TAXONOMY[cat])
    peripheral_pool = []
    for cat in profile["peripheral_categories"]:
        peripheral_pool.extend(TAXONOMY[cat])

    core = random.sample(core_pool, min(n_core, len(core_pool)))
    peripheral = random.sample(peripheral_pool, min(n_peripheral, len(peripheral_pool)))
    # small chance of an unrelated skill (people have varied backgrounds)
    extra = []
    if random.random() < 0.4:
        all_cats = list(TAXONOMY.keys())
        random_cat = random.choice(all_cats)
        extra = random.sample(TAXONOMY[random_cat], 1)

    return list(dict.fromkeys(core + peripheral + extra))  # dedupe, preserve order


def make_resume(role, seniority_years):
    profile = ROLE_PROFILES[role]
    name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    title = random.choice(profile["titles"])
    skills = pick_skills(role)

    n_jobs = 1 if seniority_years <= 2 else (2 if seniority_years <= 5 else 3)
    experience_lines = []
    for i in range(n_jobs):
        company = random.choice(COMPANIES)
        job_title = random.choice(profile["titles"])
        years_at_job = max(1, seniority_years // n_jobs)
        bullets = random.sample(profile["bullets"], k=min(3, len(profile["bullets"])))
        bullet_lines = []
        for b in bullets:
            skill = random.choice(skills[:6]) if skills else "modern tools"
            num = random.choice([10, 15, 20, 25, 30, 40, 99])
            bullet_lines.append("  - " + b.format(skill=skill, num=num))
        experience_lines.append(
            f"{job_title}, {company} ({2024 - seniority_years + i * years_at_job}-Present)\n"
            + "\n".join(bullet_lines)
        )

    summary = random.choice(SUMMARY_TEMPLATES).format(
        years=seniority_years, role_lower=role.lower(), role_title=title
    )

    degree = random.choice(DEGREES)
    university = random.choice(UNIVERSITIES)
    grad_year = 2024 - seniority_years - random.choice([0, 1, 2])

    resume_text = f"""{name}
{title}
Email: {name.lower().replace(' ', '.')}@example.com | Phone: (555) 555-{random.randint(1000,9999)}

SUMMARY
{summary}

SKILLS
{', '.join(skills)}

EXPERIENCE
{chr(10).join(experience_lines)}

EDUCATION
{degree}, {university}, {grad_year}
"""
    return name, resume_text, skills


def make_job_description(role):
    profile = ROLE_PROFILES[role]
    required_skills = pick_skills(role, n_core=5, n_peripheral=1)
    nice_to_have = pick_skills(role, n_core=3, n_peripheral=1)
    nice_to_have = [s for s in nice_to_have if s not in required_skills]

    min_years = random.choice([1, 2, 3, 5])
    title = random.choice(profile["titles"])

    jd_text = (
        f"We are hiring a {title} to join our growing team. The ideal candidate has "
        f"{min_years}+ years of relevant experience and hands-on expertise with "
        f"{', '.join(required_skills)}. Familiarity with {', '.join(nice_to_have) if nice_to_have else 'related tools'} "
        f"is a plus. Responsibilities include collaborating with cross-functional teams, "
        f"delivering high-quality work on schedule, and contributing to a fast-paced, "
        f"collaborative engineering culture."
    )

    return {
        "job_id": None,
        "title": title,
        "role_category": role,
        "min_years_experience": min_years,
        "required_skills": "; ".join(required_skills),
        "nice_to_have_skills": "; ".join(nice_to_have),
        "description": jd_text,
    }


def main(n_resumes_per_role=8, n_jobs_per_role=2):
    import csv
    import os

    os.makedirs("data/resumes", exist_ok=True)
    os.makedirs("data/job_descriptions", exist_ok=True)

    manifest = []
    for role in ROLE_PROFILES:
        for i in range(n_resumes_per_role):
            seniority = random.choice([1, 2, 3, 4, 5, 7, 9])
            name, text, skills = make_resume(role, seniority)
            fname = f"{role.replace(' ', '_')}_{i+1}_{name.replace(' ', '_')}.txt"
            with open(f"data/resumes/{fname}", "w") as f:
                f.write(text)
            manifest.append({
                "file": fname, "name": name, "role_category": role,
                "years_experience": seniority, "skills": "; ".join(skills),
            })

    with open("data/resumes_manifest.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "name", "role_category", "years_experience", "skills"])
        writer.writeheader()
        writer.writerows(manifest)

    jobs = []
    job_id = 1
    for role in ROLE_PROFILES:
        for _ in range(n_jobs_per_role):
            jd = make_job_description(role)
            jd["job_id"] = job_id
            jobs.append(jd)
            job_id += 1

    with open("data/job_descriptions/job_descriptions.csv", "w", newline="") as f:
        fieldnames = ["job_id", "title", "role_category", "min_years_experience",
                      "required_skills", "nice_to_have_skills", "description"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(jobs)

    print(f"Generated {len(manifest)} resumes in data/resumes/")
    print(f"Generated {len(jobs)} job descriptions in data/job_descriptions/job_descriptions.csv")


if __name__ == "__main__":
    main()

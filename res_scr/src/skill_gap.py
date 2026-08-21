"""Skill gap analysis with actionable competency improvement suggestions."""
from typing import Dict, List, Optional

from src.matcher import match_resume_to_jobs

# Learning catalog: actionable next steps for common competencies.
SKILL_RESOURCES: Dict[str, Dict] = {
    "Python": {
        "difficulty": "Beginner",
        "effort": "2–4 weeks",
        "priority_weight": 5,
        "action": "Complete a Python data/scripting project and publish it on GitHub.",
        "resource": "Python Official Tutorial + real-world scripts",
        "why": "Core language for data, backend, and ML roles.",
    },
    "JavaScript": {
        "difficulty": "Beginner",
        "effort": "3–5 weeks",
        "priority_weight": 4,
        "action": "Build a small interactive web app using vanilla JS, then add a framework.",
        "resource": "MDN JavaScript Guide",
        "why": "Foundation for frontend and full-stack software roles.",
    },
    "SQL": {
        "difficulty": "Beginner",
        "effort": "2–3 weeks",
        "priority_weight": 5,
        "action": "Practice joins, window functions, and aggregations on a public dataset.",
        "resource": "Mode SQL Tutorial / LeetCode Database",
        "why": "Required for analysts, PMs, and most engineering roles.",
    },
    "Excel": {
        "difficulty": "Beginner",
        "effort": "1–2 weeks",
        "priority_weight": 3,
        "action": "Master pivot tables, lookups, and dashboard charts on a sample workbook.",
        "resource": "Microsoft Excel for the web learning path",
        "why": "Still the default analysis tool in many business teams.",
    },
    "Git": {
        "difficulty": "Beginner",
        "effort": "1 week",
        "priority_weight": 4,
        "action": "Use branching, PRs, and commit history on every project going forward.",
        "resource": "GitHub Skills / Pro Git book",
        "why": "Standard collaboration workflow across engineering teams.",
    },
    "Machine Learning": {
        "difficulty": "Intermediate",
        "effort": "6–8 weeks",
        "priority_weight": 5,
        "action": "Train and evaluate 2–3 supervised models on a Kaggle-style dataset.",
        "resource": "scikit-learn User Guide + Hands-On ML",
        "why": "Core competency for Data Scientist and ML Engineer paths.",
    },
    "Deep Learning": {
        "difficulty": "Advanced",
        "effort": "8–12 weeks",
        "priority_weight": 4,
        "action": "Implement a CNN or transformer fine-tune and document the results.",
        "resource": "DeepLearning.AI / fast.ai",
        "why": "Differentiates senior DS/ML profiles from general analysts.",
    },
    "Statistics": {
        "difficulty": "Intermediate",
        "effort": "4–6 weeks",
        "priority_weight": 5,
        "action": "Practice hypothesis tests, confidence intervals, and experiment design.",
        "resource": "OpenIntro Statistics",
        "why": "Underpins trustworthy analysis, A/B tests, and model evaluation.",
    },
    "TensorFlow": {
        "difficulty": "Intermediate",
        "effort": "4–6 weeks",
        "priority_weight": 4,
        "action": "Train a neural network, save the model, and serve a simple inference API.",
        "resource": "TensorFlow tutorials",
        "why": "Production deep-learning stack used by many ML teams.",
    },
    "PyTorch": {
        "difficulty": "Intermediate",
        "effort": "4–6 weeks",
        "priority_weight": 4,
        "action": "Rebuild a small research notebook in PyTorch and log experiments.",
        "resource": "PyTorch official tutorials",
        "why": "Dominant framework for research-to-production ML.",
    },
    "Pandas": {
        "difficulty": "Beginner",
        "effort": "2–3 weeks",
        "priority_weight": 4,
        "action": "Clean, join, and visualize a messy CSV end-to-end.",
        "resource": "pandas Getting Started",
        "why": "Daily data wrangling tool for DS and DA roles.",
    },
    "Scikit-learn": {
        "difficulty": "Intermediate",
        "effort": "3–5 weeks",
        "priority_weight": 4,
        "action": "Build a pipeline with preprocessing, CV, and a classification report.",
        "resource": "scikit-learn User Guide",
        "why": "Industry baseline for classical ML workflows.",
    },
    "Data Visualization": {
        "difficulty": "Beginner",
        "effort": "2–3 weeks",
        "priority_weight": 3,
        "action": "Create a 4-chart story dashboard from a public dataset.",
        "resource": "Storytelling with Data + matplotlib/seaborn",
        "why": "Turns analysis into decisions stakeholders can act on.",
    },
    "Tableau": {
        "difficulty": "Beginner",
        "effort": "2–4 weeks",
        "priority_weight": 3,
        "action": "Publish a Tableau Public dashboard with filters and KPIs.",
        "resource": "Tableau Public training videos",
        "why": "Common BI tool for analyst and BA roles.",
    },
    "Power BI": {
        "difficulty": "Beginner",
        "effort": "2–4 weeks",
        "priority_weight": 3,
        "action": "Build a Power BI report with DAX measures and a data model.",
        "resource": "Microsoft Learn Power BI",
        "why": "Widely used in enterprise reporting teams.",
    },
    "React": {
        "difficulty": "Intermediate",
        "effort": "5–8 weeks",
        "priority_weight": 4,
        "action": "Ship a CRUD UI with routing, state, and API calls.",
        "resource": "React docs (beta) tutorial",
        "why": "Most requested frontend skill for Software Engineer roles.",
    },
    "Node.js": {
        "difficulty": "Intermediate",
        "effort": "4–6 weeks",
        "priority_weight": 4,
        "action": "Build a REST API with auth and persist data in SQL or MongoDB.",
        "resource": "Node.js docs + Express guide",
        "why": "Pairs with JavaScript for full-stack delivery.",
    },
    "Docker": {
        "difficulty": "Intermediate",
        "effort": "2–3 weeks",
        "priority_weight": 4,
        "action": "Containerize an app and run it with docker compose.",
        "resource": "Docker Get Started",
        "why": "Baseline packaging skill for SWE, MLOps, and DevOps.",
    },
    "Kubernetes": {
        "difficulty": "Advanced",
        "effort": "6–8 weeks",
        "priority_weight": 4,
        "action": "Deploy a containerized service with a Deployment, Service, and Ingress.",
        "resource": "Kubernetes official tutorials",
        "why": "Production orchestration skill for DevOps and ML Engineers.",
    },
    "AWS": {
        "difficulty": "Intermediate",
        "effort": "6–8 weeks",
        "priority_weight": 4,
        "action": "Deploy an app using S3, IAM, and either EC2 or Lambda.",
        "resource": "AWS Skill Builder / Cloud Practitioner path",
        "why": "Most common cloud platform in job descriptions.",
    },
    "CI/CD": {
        "difficulty": "Intermediate",
        "effort": "2–4 weeks",
        "priority_weight": 4,
        "action": "Add GitHub Actions that lint, test, and deploy on merge.",
        "resource": "GitHub Actions docs",
        "why": "Shows you can ship reliably, not just write code.",
    },
    "REST API": {
        "difficulty": "Beginner",
        "effort": "2–3 weeks",
        "priority_weight": 4,
        "action": "Design and document 5 endpoints with status codes and pagination.",
        "resource": "MDN HTTP / OpenAPI spec",
        "why": "How most services talk to each other.",
    },
    "Agile": {
        "difficulty": "Beginner",
        "effort": "1–2 weeks",
        "priority_weight": 2,
        "action": "Practice writing user stories, acceptance criteria, and sprint reviews.",
        "resource": "Atlassian Agile Coach",
        "why": "Default delivery process for product and engineering teams.",
    },
    "Scrum": {
        "difficulty": "Beginner",
        "effort": "1–2 weeks",
        "priority_weight": 2,
        "action": "Shadow or run a sprint ceremony and capture a retrospective.",
        "resource": "Scrum Guide",
        "why": "Common Agile flavor used by PMs and BAs.",
    },
    "JIRA": {
        "difficulty": "Beginner",
        "effort": "1 week",
        "priority_weight": 2,
        "action": "Create a sample board with epics, stories, and a simple workflow.",
        "resource": "Atlassian Jira getting started",
        "why": "Work-tracking tool used by most product orgs.",
    },
    "Communication": {
        "difficulty": "Beginner",
        "effort": "Ongoing",
        "priority_weight": 3,
        "action": "Write a 1-page decision memo for a past project and present it.",
        "resource": "Manager Tools / technical writing guides",
        "why": "Critical for BA, PM, and UX collaboration.",
    },
    "Leadership": {
        "difficulty": "Intermediate",
        "effort": "Ongoing",
        "priority_weight": 3,
        "action": "Lead a small project: set goals, unblock others, and report outcomes.",
        "resource": "The Manager's Path (selected chapters)",
        "why": "Expected for Product Manager and senior IC tracks.",
    },
    "Project Management": {
        "difficulty": "Intermediate",
        "effort": "3–4 weeks",
        "priority_weight": 3,
        "action": "Plan a project with milestones, risks, and a RACI chart.",
        "resource": "PMI / Google Project Management intro",
        "why": "Helps PMs and BAs ship scoped work on time.",
    },
    "A/B Testing": {
        "difficulty": "Intermediate",
        "effort": "2–3 weeks",
        "priority_weight": 4,
        "action": "Design an experiment: hypothesis, metric, sample size, and decision rule.",
        "resource": "Trustworthy Online Controlled Experiments",
        "why": "Core PM/analyst skill for product decisions.",
    },
    "Figma": {
        "difficulty": "Beginner",
        "effort": "2–3 weeks",
        "priority_weight": 4,
        "action": "Redesign a real screen and share a clickable prototype.",
        "resource": "Figma Learn",
        "why": "Standard design tool for UX and PM collaboration.",
    },
    "Adobe XD": {
        "difficulty": "Beginner",
        "effort": "2 weeks",
        "priority_weight": 2,
        "action": "Prototype a 5-screen flow with interactions.",
        "resource": "Adobe XD tutorials",
        "why": "Still listed on some UX job descriptions.",
    },
    "Wireframing": {
        "difficulty": "Beginner",
        "effort": "1–2 weeks",
        "priority_weight": 3,
        "action": "Produce low-fi wireframes before any high-fi mockups.",
        "resource": "NN/g wireframing articles",
        "why": "Forces UX thinking before visual polish.",
    },
    "Prototyping": {
        "difficulty": "Beginner",
        "effort": "2 weeks",
        "priority_weight": 3,
        "action": "User-test a clickable prototype with 3 people and log findings.",
        "resource": "Figma prototyping docs",
        "why": "Validates UX ideas before engineering spend.",
    },
    "UI/UX Design": {
        "difficulty": "Intermediate",
        "effort": "6–8 weeks",
        "priority_weight": 5,
        "action": "Complete a case study: research, flows, UI, and usability notes.",
        "resource": "Laws of UX + Refactoring UI",
        "why": "Headline competency for UX Designer roles.",
    },
    "User Research": {
        "difficulty": "Intermediate",
        "effort": "3–4 weeks",
        "priority_weight": 4,
        "action": "Run 5 interviews, synthesize themes, and map pain points.",
        "resource": "NN/g research methods",
        "why": "Evidence behind good UX and PM decisions.",
    },
    "Spark": {
        "difficulty": "Advanced",
        "effort": "4–6 weeks",
        "priority_weight": 3,
        "action": "Process a large CSV with Spark SQL and write partitioned output.",
        "resource": "Apache Spark docs",
        "why": "Needed for large-scale ML and data pipelines.",
    },
    "MLOps": {
        "difficulty": "Advanced",
        "effort": "6–8 weeks",
        "priority_weight": 4,
        "action": "Add model versioning, monitoring, and a retraining trigger to a project.",
        "resource": "Made With ML / MLflow docs",
        "why": "Separates ML Engineers from notebook-only data scientists.",
    },
    "Terraform": {
        "difficulty": "Intermediate",
        "effort": "3–5 weeks",
        "priority_weight": 4,
        "action": "Define and apply a small AWS/GCP stack as code.",
        "resource": "HashiCorp Terraform tutorials",
        "why": "Infrastructure-as-code standard for DevOps.",
    },
    "Linux": {
        "difficulty": "Beginner",
        "effort": "2–3 weeks",
        "priority_weight": 3,
        "action": "Practice shell, permissions, processes, and systemd on a VM.",
        "resource": "Linux Journey",
        "why": "Daily environment for DevOps and backend work.",
    },
    "Jenkins": {
        "difficulty": "Intermediate",
        "effort": "2–3 weeks",
        "priority_weight": 2,
        "action": "Create a pipeline job that builds and tests a sample repo.",
        "resource": "Jenkins Pipeline docs",
        "why": "Still common in enterprise CI setups.",
    },
}


def _catalog_entry(skill: str) -> Dict:
    """Return catalog metadata for a skill, with a generic fallback."""
    if skill in SKILL_RESOURCES:
        entry = dict(SKILL_RESOURCES[skill])
        entry["skill"] = skill
        return entry
    return {
        "skill": skill,
        "difficulty": "Intermediate",
        "effort": "2–4 weeks",
        "priority_weight": 3,
        "action": f"Build a small portfolio project that demonstrates {skill} in a real workflow.",
        "resource": "Official docs and a guided course for this skill",
        "why": f"{skill} appears in target job descriptions for this career.",
    }


def _readiness_label(match_score: float) -> str:
    if match_score >= 80:
        return "Ready"
    if match_score >= 55:
        return "Nearly ready"
    if match_score >= 30:
        return "Developing"
    return "Foundational"


def _priority_rank(entry: Dict, index: int) -> str:
    weight = entry.get("priority_weight", 3)
    if weight >= 5 or index < 2:
        return "High"
    if weight >= 3:
        return "Medium"
    return "Low"


def build_improvement_plan(missing_skills: List[str], limit: int = 8) -> List[Dict]:
    """Turn missing skills into ranked, actionable competency suggestions."""
    ranked = sorted(
        (_catalog_entry(skill) for skill in missing_skills),
        key=lambda e: e.get("priority_weight", 0),
        reverse=True,
    )
    plan = []
    for i, entry in enumerate(ranked[:limit]):
        plan.append({
            "skill": entry["skill"],
            "priority": _priority_rank(entry, i),
            "difficulty": entry["difficulty"],
            "effort": entry["effort"],
            "action": entry["action"],
            "resource": entry["resource"],
            "why": entry["why"],
        })
    return plan


def analyze_skill_gap(
    resume_skills: List[str],
    top_career: str,
    career_probability: float = 0.0,
    job_matches: Optional[List[Dict]] = None,
) -> Dict:
    """
    Full skill-gap report for the predicted career plus alignment across jobs.

    Returns matched/missing skills, readiness, improvement suggestions,
    and per-career alignment metrics used by the dashboard and export.
    """
    if job_matches is None:
        job_matches = match_resume_to_jobs(resume_skills)

    target = next((j for j in job_matches if j["career"] == top_career), None)
    if not target:
        target = {
            "career": top_career,
            "match_score": 0.0,
            "matched_skills": resume_skills[:5],
            "missing_skills": [],
            "description": "",
        }

    match_score = float(target.get("match_score", 0.0))
    matched = target.get("matched_skills", [])
    missing = target.get("missing_skills", [])
    suggestions = build_improvement_plan(missing)

    alignments = [
        {
            "career": job["career"],
            "skill_alignment": job.get("match_score", 0.0),
            "matched_count": len(job.get("matched_skills", [])),
            "missing_count": len(job.get("missing_skills", [])),
        }
        for job in job_matches
    ]

    return {
        "career": top_career,
        "career_probability": round(float(career_probability), 1),
        "match_score": match_score,
        "readiness": _readiness_label(match_score),
        "matched_skills": matched,
        "missing_skills": missing,
        "required_count": len(matched) + len(missing),
        "matched_count": len(matched),
        "missing_count": len(missing),
        "suggestions": suggestions,
        "summary": (
            f"You match {len(matched)} of {len(matched) + len(missing)} required "
            f"{top_career} skills ({match_score:.0f}% alignment). "
            f"Focus next on {suggestions[0]['skill']}."
            if suggestions
            else f"You already cover the listed {top_career} skill set."
        ),
        "career_alignments": alignments,
        "description": target.get("description", ""),
    }

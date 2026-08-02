"""Match extracted skills to job requirements."""
from typing import Dict, List, Tuple

import pandas as pd

from src.config import JOB_DESCRIPTIONS_CSV


def load_job_descriptions() -> pd.DataFrame:
    """Load job descriptions dataset."""
    if not JOB_DESCRIPTIONS_CSV.exists():
        return pd.DataFrame(columns=["career", "required_skills", "description"])
    return pd.read_csv(JOB_DESCRIPTIONS_CSV)


def parse_skills(skills_str: str) -> List[str]:
    """Parse comma-separated skills string."""
    if pd.isna(skills_str) or not skills_str:
        return []
    return [s.strip() for s in str(skills_str).split(",") if s.strip()]


def compute_skill_match(resume_skills: List[str], required_skills: List[str]) -> Tuple[float, List[str], List[str]]:
    """
    Compute skill match score between resume and job requirements.
    Returns (match_ratio, matched_skills, missing_skills).
    """
    if not required_skills:
        return 0.0, [], []

    resume_lower = {s.lower() for s in resume_skills}
    matched = []
    missing = []

    for skill in required_skills:
        if skill.lower() in resume_lower or any(skill.lower() in r for r in resume_lower):
            matched.append(skill)
        else:
            missing.append(skill)

    ratio = len(matched) / len(required_skills) if required_skills else 0.0
    return ratio, matched, missing


def match_resume_to_jobs(resume_skills: List[str]) -> List[Dict]:
    """Match resume skills against all job descriptions."""
    jobs_df = load_job_descriptions()
    if jobs_df.empty:
        return []

    results = []
    for _, row in jobs_df.iterrows():
        required = parse_skills(row.get("required_skills", ""))
        ratio, matched, missing = compute_skill_match(resume_skills, required)
        results.append({
            "career": row["career"],
            "match_score": round(ratio * 100, 1),
            "matched_skills": matched,
            "missing_skills": missing,
            "description": row.get("description", ""),
        })

    results.sort(key=lambda x: x["match_score"], reverse=True)
    return results

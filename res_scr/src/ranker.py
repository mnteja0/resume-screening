"""Rank career predictions by probability."""
from typing import Dict, List

from src.skill_gap import analyze_skill_gap


def rank_predictions(probabilities: Dict[str, float], top_n: int = 5) -> List[Dict]:
    """Rank career predictions by probability score."""
    sorted_preds = sorted(probabilities.items(), key=lambda x: x[1], reverse=True)
    return [
        {"career": career, "probability": round(prob * 100, 1)}
        for career, prob in sorted_preds[:top_n]
    ]


def get_top_prediction(probabilities: Dict[str, float]) -> Dict:
    """Get the top career prediction."""
    ranked = rank_predictions(probabilities, top_n=1)
    return ranked[0] if ranked else {"career": "Unknown", "probability": 0.0}


def generate_skill_gap_analysis(
    resume_skills: List[str],
    job_matches: List[Dict],
    top_career: str,
    career_probability: float = 0.0,
) -> Dict:
    """Generate skill gap analysis with improvement suggestions."""
    return analyze_skill_gap(
        resume_skills=resume_skills,
        top_career=top_career,
        career_probability=career_probability,
        job_matches=job_matches,
    )

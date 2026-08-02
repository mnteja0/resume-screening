"""Rank career predictions by probability."""
from typing import Dict, List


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
) -> Dict:
    """Generate skill gap analysis for the top predicted career."""
    target = next((j for j in job_matches if j["career"] == top_career), None)
    if not target:
        return {
            "career": top_career,
            "matched_skills": resume_skills[:5],
            "missing_skills": [],
            "match_score": 0.0,
        }

    return {
        "career": top_career,
        "matched_skills": target.get("matched_skills", []),
        "missing_skills": target.get("missing_skills", []),
        "match_score": target.get("match_score", 0.0),
    }

"""Text preprocessing for resume data."""
import re
from typing import List

from src.utils import clean_text


def normalize_resume(text: str) -> str:
    """Normalize resume text for model input."""
    text = clean_text(text)
    text = text.lower()
    text = re.sub(r"[^\w\s\.\,\-\+\#\@]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_sections(text: str) -> dict:
    """Extract common resume sections."""
    sections = {
        "skills": "",
        "experience": "",
        "education": "",
        "summary": "",
    }
    text_lower = text.lower()

    section_patterns = {
        "skills": r"(?:skills|technical skills|core competencies)[:\s]*(.+?)(?=\n(?:experience|education|projects|work|$))",
        "experience": r"(?:experience|work experience|employment)[:\s]*(.+?)(?=\n(?:education|skills|projects|$))",
        "education": r"(?:education|academic)[:\s]*(.+?)(?=\n(?:experience|skills|projects|$))",
        "summary": r"(?:summary|objective|profile)[:\s]*(.+?)(?=\n(?:experience|education|skills|$))",
    }

    for section, pattern in section_patterns.items():
        match = re.search(pattern, text_lower, re.DOTALL | re.IGNORECASE)
        if match:
            sections[section] = match.group(1).strip()

    return sections


def combine_features(text: str, skills: List[str], roles: List[str], education: List[str]) -> str:
    """Combine resume text with extracted entities for richer features."""
    parts = [text]
    if skills:
        parts.append("skills: " + " ".join(skills))
    if roles:
        parts.append("roles: " + " ".join(roles))
    if education:
        parts.append("education: " + " ".join(education))
    return " ".join(parts)

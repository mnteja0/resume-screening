"""SpaCy NER-based skill, role, and education extraction."""
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import spacy
from spacy.language import Language
from spacy.tokens import Doc, Span

from src.config import EDUCATION, ENTITY_COLORS, ROLES, SKILLS, SPACY_MODEL
from src.utils import clean_text


@dataclass
class ExtractedEntities:
    """Container for extracted resume entities."""
    skills: List[str] = field(default_factory=list)
    roles: List[str] = field(default_factory=list)
    education: List[str] = field(default_factory=list)
    organizations: List[str] = field(default_factory=list)
    all_entities: List[Tuple[str, str, int, int]] = field(default_factory=list)


_nlp: Optional[Language] = None


def get_nlp() -> Language:
    """Load SpaCy model with custom EntityRuler."""
    global _nlp
    if _nlp is not None:
        return _nlp

    try:
        nlp = spacy.load(SPACY_MODEL)
    except OSError:
        raise RuntimeError(
            f"SpaCy model '{SPACY_MODEL}' not found. "
            f"Run: python -m spacy download {SPACY_MODEL}"
        )

    ruler = nlp.add_pipe("entity_ruler", before="ner")

    patterns = []
    for skill in SKILLS:
        patterns.append({"label": "SKILL", "pattern": skill})
    for role in ROLES:
        patterns.append({"label": "ROLE", "pattern": role})
    for edu in EDUCATION:
        patterns.append({"label": "EDUCATION", "pattern": edu})

    ruler.add_patterns(patterns)
    _nlp = nlp
    return _nlp


def extract_entities(text: str) -> ExtractedEntities:
    """Extract skills, roles, and education using SpaCy NER + EntityRuler."""
    text = clean_text(text)
    nlp = get_nlp()
    doc = nlp(text)

    result = ExtractedEntities()
    seen = set()

    for ent in doc.ents:
        key = (ent.text.lower(), ent.label_)
        if key in seen:
            continue
        seen.add(key)

        result.all_entities.append((ent.text, ent.label_, ent.start_char, ent.end_char))

        if ent.label_ == "SKILL":
            result.skills.append(ent.text)
        elif ent.label_ == "ROLE":
            result.roles.append(ent.text)
        elif ent.label_ in ("EDUCATION", "DEGREE"):
            result.education.append(ent.text)
        elif ent.label_ == "ORG":
            result.organizations.append(ent.text)

    # Fallback keyword matching for skills not caught by NER
    text_lower = text.lower()
    for skill in SKILLS:
        if skill.lower() in text_lower and skill not in result.skills:
            idx = text_lower.find(skill.lower())
            if idx >= 0:
                result.skills.append(skill)
                result.all_entities.append((skill, "SKILL", idx, idx + len(skill)))

    # Deduplicate while preserving order
    result.skills = list(dict.fromkeys(result.skills))
    result.roles = list(dict.fromkeys(result.roles))
    result.education = list(dict.fromkeys(result.education))
    result.organizations = list(dict.fromkeys(result.organizations))

    return result


def highlight_entities(text: str, entities: List[Tuple[str, str, int, int]]) -> str:
    """Generate HTML with color-coded entity highlights."""
    if not entities:
        return _escape_html(text)

    # Sort by start position, handle overlaps by preferring longer spans
    sorted_ents = sorted(entities, key=lambda x: (x[2], -(x[3] - x[2])))
    filtered = []
    last_end = -1
    for ent_text, label, start, end in sorted_ents:
        if start >= last_end:
            filtered.append((ent_text, label, start, end))
            last_end = end

    html_parts = []
    cursor = 0

    for ent_text, label, start, end in filtered:
        if start > cursor:
            html_parts.append(_escape_html(text[cursor:start]))

        color = ENTITY_COLORS.get(label, "#888888")
        display_label = label.lower()
        html_parts.append(
            f'<span class="entity entity-{display_label}" '
            f'style="background-color:{color};" '
            f'title="{label}">{_escape_html(text[start:end])}</span>'
        )
        cursor = end

    if cursor < len(text):
        html_parts.append(_escape_html(text[cursor:]))

    return "".join(html_parts)


def _escape_html(text: str) -> str:
    """Escape HTML special characters."""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("\n", "<br>")
    )


def entities_to_dict(entities: ExtractedEntities) -> Dict:
    """Convert ExtractedEntities to dictionary."""
    return {
        "skills": entities.skills,
        "roles": entities.roles,
        "education": entities.education,
        "organizations": entities.organizations,
        "counts": {
            "skills": len(entities.skills),
            "roles": len(entities.roles),
            "education": len(entities.education),
        },
    }

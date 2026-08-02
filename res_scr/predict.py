"""Career prediction using trained Logistic Regression model."""
from pathlib import Path
from typing import Dict, List, Optional

import numpy as np

from src.config import (
    CLASSIFIER_PATH,
    LABEL_ENCODER_PATH,
    METRICS_PATH,
    TFIDF_PATH,
)
from src.matcher import match_resume_to_jobs
from src.preprocess import combine_features, normalize_resume
from src.ranker import generate_skill_gap_analysis, get_top_prediction, rank_predictions
from src.skill_extractor import extract_entities
from src.utils import load_pickle


class CareerPredictor:
    """Predict career paths from resume text."""

    def __init__(self):
        self.tfidf = None
        self.classifier = None
        self.label_encoder = None
        self.metrics = None
        self._loaded = False

    def load_models(self) -> bool:
        """Load trained models from disk."""
        required = [TFIDF_PATH, CLASSIFIER_PATH, LABEL_ENCODER_PATH]
        if not all(p.exists() for p in required):
            return False

        self.tfidf = load_pickle(TFIDF_PATH)
        self.classifier = load_pickle(CLASSIFIER_PATH)
        self.label_encoder = load_pickle(LABEL_ENCODER_PATH)
        if METRICS_PATH.exists():
            self.metrics = load_pickle(METRICS_PATH)
        self._loaded = True
        return True

    def predict(self, resume_text: str) -> Dict:
        """Full prediction pipeline: extract entities, predict career, rank results."""
        if not self._loaded and not self.load_models():
            raise RuntimeError(
                "Models not trained yet. Run: python train.py"
            )

        entities = extract_entities(resume_text)
        feature_text = combine_features(
            normalize_resume(resume_text),
            entities.skills,
            entities.roles,
            entities.education,
        )

        X = self.tfidf.transform([feature_text])
        probabilities = self.classifier.predict_proba(X)[0]
        classes = self.label_encoder.classes_

        prob_dict = {cls: float(prob) for cls, prob in zip(classes, probabilities)}
        ranked = rank_predictions(prob_dict, top_n=5)
        top = get_top_prediction(prob_dict)
        job_matches = match_resume_to_jobs(entities.skills)
        skill_gap = generate_skill_gap_analysis(
            entities.skills, job_matches, top["career"]
        )

        return {
            "top_prediction": top,
            "ranked_predictions": ranked,
            "entities": {
                "skills": entities.skills,
                "roles": entities.roles,
                "education": entities.education,
                "organizations": entities.organizations,
            },
            "skill_gap": skill_gap,
            "job_matches": job_matches[:3],
            "metrics": self.metrics or {},
        }


def predict_career(resume_text: str) -> Dict:
    """Convenience function for career prediction."""
    predictor = CareerPredictor()
    return predictor.predict(resume_text)

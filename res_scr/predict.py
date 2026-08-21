"""Career prediction using Logistic Regression, Random Forest, and XGBoost."""
from typing import Dict, List

from src.config import (
    CLASSIFIER_LR_PATH,
    CLASSIFIER_RF_PATH,
    CLASSIFIER_XGB_PATH,
    LABEL_ENCODER_PATH,
    METRICS_PATH,
    MODEL_DISPLAY_NAMES,
    MODEL_PATHS,
    TFIDF_PATH,
)
from src.matcher import match_resume_to_jobs
from src.preprocess import combine_features, normalize_resume
from src.ranker import generate_skill_gap_analysis, get_top_prediction, rank_predictions
from src.skill_extractor import extract_entities
from src.utils import load_pickle


class CareerPredictor:
    """Predict career paths from resume text using multiple ML models."""

    def __init__(self):
        self.tfidf = None
        self.classifiers: Dict[str, object] = {}
        self.label_encoder = None
        self.metrics = None
        self._loaded = False

    def load_models(self) -> bool:
        """Load trained models from disk."""
        required = [
            TFIDF_PATH,
            LABEL_ENCODER_PATH,
            CLASSIFIER_LR_PATH,
            CLASSIFIER_RF_PATH,
            CLASSIFIER_XGB_PATH,
        ]
        if not all(p.exists() for p in required):
            return False

        self.tfidf = load_pickle(TFIDF_PATH)
        self.label_encoder = load_pickle(LABEL_ENCODER_PATH)
        for name, path in MODEL_PATHS.items():
            self.classifiers[name] = load_pickle(path)
        if METRICS_PATH.exists():
            self.metrics = load_pickle(METRICS_PATH)
        self._loaded = True
        return True

    def _predict_with_classifier(self, classifier, feature_text: str) -> Dict:
        """Run a single classifier and return ranked predictions."""
        X = self.tfidf.transform([feature_text])
        probabilities = classifier.predict_proba(X)[0]
        classes = self.label_encoder.classes_
        prob_dict = {cls: float(prob) for cls, prob in zip(classes, probabilities)}
        ranked = rank_predictions(prob_dict, top_n=5)
        top = get_top_prediction(prob_dict)
        return {
            "top_prediction": top,
            "ranked_predictions": ranked,
            "probabilities": prob_dict,
        }

    def predict(self, resume_text: str) -> Dict:
        """Full prediction pipeline: extract entities, run all models, rank results."""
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

        model_results = {}
        all_probabilities: List[Dict[str, float]] = []

        for name, classifier in self.classifiers.items():
            result = self._predict_with_classifier(classifier, feature_text)
            all_probabilities.append(result["probabilities"])
            model_metrics = {}
            if self.metrics and name in self.metrics:
                model_metrics = {
                    "top1_accuracy": self.metrics[name].get("top1_accuracy", 0),
                    "top3_accuracy": self.metrics[name].get("top3_accuracy", 0),
                }
            model_results[name] = {
                "display_name": MODEL_DISPLAY_NAMES.get(name, name),
                "top_prediction": result["top_prediction"],
                "ranked_predictions": result["ranked_predictions"],
                "metrics": model_metrics,
            }

        # Ensemble: average probabilities across all models
        ensemble_probs: Dict[str, float] = {}
        for probs in all_probabilities:
            for career, prob in probs.items():
                ensemble_probs[career] = ensemble_probs.get(career, 0.0) + prob
        for career in ensemble_probs:
            ensemble_probs[career] /= len(all_probabilities)

        ensemble_ranked = rank_predictions(ensemble_probs, top_n=5)
        ensemble_top = get_top_prediction(ensemble_probs)

        job_matches = match_resume_to_jobs(entities.skills)
        skill_gap = generate_skill_gap_analysis(
            entities.skills,
            job_matches,
            ensemble_top["career"],
            career_probability=ensemble_top.get("probability", 0.0),
        )

        return {
            "models": model_results,
            "ensemble": {
                "top_prediction": ensemble_top,
                "ranked_predictions": ensemble_ranked,
            },
            # Backward-compatible top-level fields (ensemble consensus)
            "top_prediction": ensemble_top,
            "ranked_predictions": ensemble_ranked,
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

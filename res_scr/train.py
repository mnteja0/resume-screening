"""Train Logistic Regression, Random Forest, and XGBoost classifiers."""
import sys
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    CLASSIFIER_LR_PATH,
    CLASSIFIER_RF_PATH,
    CLASSIFIER_XGB_PATH,
    CV_FOLDS,
    LABEL_ENCODER_PATH,
    LR_PARAM_GRID,
    METRICS_PATH,
    RANDOM_STATE,
    RESUMES_CSV,
    RF_PARAM_GRID,
    TEST_SIZE,
    TFIDF_MAX_FEATURES,
    TFIDF_NGRAM_RANGE,
    TFIDF_PATH,
    XGB_PARAM_GRID,
)
from src.preprocess import normalize_resume
from src.utils import ensure_dir, save_pickle


def load_training_data() -> pd.DataFrame:
    """Load resume training dataset."""
    if not RESUMES_CSV.exists():
        raise FileNotFoundError(
            f"Training data not found at {RESUMES_CSV}. "
            "Ensure data/resumes.csv exists."
        )
    df = pd.read_csv(RESUMES_CSV)
    required = {"resume_text", "career"}
    if not required.issubset(df.columns):
        raise ValueError(f"Dataset must contain columns: {required}")
    return df.dropna(subset=["resume_text", "career"])


def compute_top3_accuracy(classifier, X_test, y_test) -> float:
    """Compute top-3 accuracy (true label in top 3 predictions)."""
    probas = classifier.predict_proba(X_test)
    top3_hits = sum(
        1 for i, true_label in enumerate(y_test)
        if true_label in probas[i].argsort()[-3:][::-1]
    )
    return top3_hits / len(y_test)


def evaluate_classifier(classifier, X_test, y_test, label_encoder) -> dict:
    """Evaluate a trained classifier and return metrics."""
    y_pred = classifier.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    top3_accuracy = compute_top3_accuracy(classifier, X_test, y_test)
    report = classification_report(
        y_test,
        y_pred,
        target_names=label_encoder.classes_,
        output_dict=True,
    )
    return {
        "top1_accuracy": round(accuracy * 100, 1),
        "top3_accuracy": round(top3_accuracy * 100, 1),
        "classification_report": report,
        "best_params": getattr(classifier, "best_params_", {}),
    }


def tune_and_train(base_estimator, param_grid, X_train, y_train, model_name: str):
    """Cross-validated hyperparameter tuning with RandomizedSearchCV."""
    print(f"  Tuning {model_name} ({CV_FOLDS}-fold CV)...")
    search = RandomizedSearchCV(
        base_estimator,
        param_grid,
        n_iter=10,
        cv=CV_FOLDS,
        scoring="accuracy",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    search.fit(X_train, y_train)
    print(f"    Best params: {search.best_params_}")
    print(f"    CV score: {search.best_score_ * 100:.1f}%")
    return search.best_estimator_


def train_model():
    """Train TF-IDF + all three classifiers and save models."""
    print("Loading training data...")
    df = load_training_data()
    print(f"  Loaded {len(df)} resumes across {df['career'].nunique()} careers")

    df["processed_text"] = df["resume_text"].apply(normalize_resume)
    X = df["processed_text"].values
    y = df["career"].values

    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(y)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=TEST_SIZE, random_state=RANDOM_STATE, stratify=y_encoded
    )

    print("Training TF-IDF vectorizer...")
    tfidf = TfidfVectorizer(
        max_features=TFIDF_MAX_FEATURES,
        ngram_range=TFIDF_NGRAM_RANGE,
        stop_words="english",
        sublinear_tf=True,
    )
    X_train_tfidf = tfidf.fit_transform(X_train)
    X_test_tfidf = tfidf.transform(X_test)

    classifiers = {}

    print("\nTraining Logistic Regression...")
    lr_base = LogisticRegression(
        max_iter=1000,
        random_state=RANDOM_STATE,
        class_weight="balanced",
    )
    classifiers["logistic_regression"] = tune_and_train(
        lr_base, LR_PARAM_GRID, X_train_tfidf, y_train, "Logistic Regression"
    )

    print("\nTraining Random Forest...")
    rf_base = RandomForestClassifier(
        random_state=RANDOM_STATE,
        class_weight="balanced",
        n_jobs=-1,
    )
    classifiers["random_forest"] = tune_and_train(
        rf_base, RF_PARAM_GRID, X_train_tfidf, y_train, "Random Forest"
    )

    print("\nTraining XGBoost...")
    xgb_base = XGBClassifier(
        random_state=RANDOM_STATE,
        eval_metric="mlogloss",
    )
    classifiers["xgboost"] = tune_and_train(
        xgb_base, XGB_PARAM_GRID, X_train_tfidf, y_train, "XGBoost"
    )

    all_metrics = {
        "train_size": len(X_train),
        "test_size": len(X_test),
        "num_classes": len(label_encoder.classes_),
        "classes": list(label_encoder.classes_),
    }

    print(f"\n{'=' * 60}")
    print(f"{'Model':<25} {'Top-1':>10} {'Top-3':>10}")
    print(f"{'-' * 60}")

    for name, clf in classifiers.items():
        metrics = evaluate_classifier(clf, X_test_tfidf, y_test, label_encoder)
        all_metrics[name] = metrics
        print(
            f"{name.replace('_', ' ').title():<25} "
            f"{metrics['top1_accuracy']:>9.1f}% "
            f"{metrics['top3_accuracy']:>9.1f}%"
        )

    print(f"{'=' * 60}\n")

    ensure_dir(TFIDF_PATH.parent)
    save_pickle(tfidf, TFIDF_PATH)
    save_pickle(label_encoder, LABEL_ENCODER_PATH)
    save_pickle(classifiers["logistic_regression"], CLASSIFIER_LR_PATH)
    save_pickle(classifiers["random_forest"], CLASSIFIER_RF_PATH)
    save_pickle(classifiers["xgboost"], CLASSIFIER_XGB_PATH)
    save_pickle(all_metrics, METRICS_PATH)

    print(f"Models saved to {TFIDF_PATH.parent}/")
    return all_metrics


if __name__ == "__main__":
    train_model()

"""Train Logistic Regression classifier on historical career dataset."""
import sys
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    CLASSIFIER_PATH,
    LABEL_ENCODER_PATH,
    METRICS_PATH,
    RANDOM_STATE,
    RESUMES_CSV,
    TEST_SIZE,
    TFIDF_MAX_FEATURES,
    TFIDF_NGRAM_RANGE,
    TFIDF_PATH,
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


def train_model():
    """Train TF-IDF + Logistic Regression and save models."""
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

    print("Training Logistic Regression classifier...")
    classifier = LogisticRegression(
        max_iter=1000,
        random_state=RANDOM_STATE,
        class_weight="balanced",
        solver="lbfgs",
    )
    classifier.fit(X_train_tfidf, y_train)

    y_pred = classifier.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)

    # Top-3 accuracy (coverage metric)
    probas = classifier.predict_proba(X_test_tfidf)
    top3_hits = sum(
        1 for i, true_label in enumerate(y_test)
        if true_label in probas[i].argsort()[-3:][::-1]
    )
    top3_accuracy = top3_hits / len(y_test)

    report = classification_report(
        y_test, y_pred,
        target_names=label_encoder.classes_,
        output_dict=True,
    )

    metrics = {
        "top1_accuracy": round(accuracy * 100, 1),
        "top3_accuracy": round(top3_accuracy * 100, 1),
        "train_size": len(X_train),
        "test_size": len(X_test),
        "num_classes": len(label_encoder.classes_),
        "classes": list(label_encoder.classes_),
        "classification_report": report,
    }

    print(f"\n{'='*50}")
    print(f"Top-1 Accuracy: {metrics['top1_accuracy']}%")
    print(f"Top-3 Accuracy: {metrics['top3_accuracy']}%")
    print(f"Classes: {', '.join(label_encoder.classes_)}")
    print(f"{'='*50}\n")

    ensure_dir(TFIDF_PATH.parent)
    save_pickle(tfidf, TFIDF_PATH)
    save_pickle(classifier, CLASSIFIER_PATH)
    save_pickle(label_encoder, LABEL_ENCODER_PATH)
    save_pickle(metrics, METRICS_PATH)

    print(f"Models saved to {TFIDF_PATH.parent}/")
    return metrics


if __name__ == "__main__":
    train_model()

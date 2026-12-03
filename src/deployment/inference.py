
"""Model inference utilities for uploaded banking reviews."""

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from src.deployment.schema import CATEGORIES


PROJECT_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = PROJECT_ROOT / "models" / "final_model.joblib"


def load_classification_resources():
    """Load the saved classifier and its matching sentence encoder."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model artifact not found: {MODEL_PATH}")

    artifact = joblib.load(MODEL_PATH)

    required_keys = {"model", "encoder", "labels"}
    missing_keys = required_keys.difference(artifact.keys())

    if missing_keys:
        raise ValueError(
            f"Model artifact is missing keys: {sorted(missing_keys)}"
        )

    model = artifact["model"]
    encoder = SentenceTransformer(artifact["encoder"])

    model_classes = list(model.classes_)
    artifact_labels = list(artifact["labels"])

    if set(model_classes) != set(CATEGORIES):
        raise ValueError(
            "The classifier classes do not match the approved categories."
        )

    if set(artifact_labels) != set(CATEGORIES):
        raise ValueError(
            "The artifact labels do not match the approved categories."
        )

    if model.n_features_in_ != encoder.get_sentence_embedding_dimension():
        raise ValueError(
            "Encoder output dimensions do not match the classifier's "
            "expected input features."
        )

    return model, encoder


def classify_reviews(
    reviews: pd.DataFrame,
    model,
    encoder,
    batch_size: int = 32,
) -> pd.DataFrame:
    """Predict categories and estimated confidence for uploaded reviews."""

    if reviews.empty:
        raise ValueError("There are no accepted reviews to classify.")

    if "review_text" not in reviews.columns:
        raise ValueError("The input data must contain review_text.")

    texts = reviews["review_text"].fillna("").astype(str).tolist()

    if any(not text.strip() for text in texts):
        raise ValueError("The input contains empty review text.")

    embeddings = encoder.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
    )

    if embeddings.shape[1] != model.n_features_in_:
        raise ValueError(
            f"Expected {model.n_features_in_} features, "
            f"but received {embeddings.shape[1]}."
        )

    probabilities = model.predict_proba(embeddings)

    class_indices = np.argmax(probabilities, axis=1)
    predicted_categories = model.classes_[class_indices]
    confidence_scores = np.max(probabilities, axis=1)

    results = reviews.copy()
    results["category"] = predicted_categories
    results["category_source"] = "model_prediction"
    results["confidence"] = confidence_scores.astype(float)

    return results

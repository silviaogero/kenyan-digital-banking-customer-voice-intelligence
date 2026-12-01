"""Predict categories for the historical reviews that have no human label.

The saved final model is a dict with ``model``, ``labels`` and ``name``. The encoder is passed
in as a function so the logic can be tested without downloading the language model.
"""

from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd

from src.deployment.schema import CATEGORIES, PREDICTION_COLUMNS, probability_column


def select_unlabelled(reviews: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    """Reviews that have no human label. Human-labelled reviews are never predicted."""
    return reviews[~reviews["review_id"].isin(labels["review_id"])].reset_index(drop=True)


def predict_reviews(reviews: pd.DataFrame, artifact: dict, encode=None, predicted_at=None) -> pd.DataFrame:
    """One prediction row per review, in the ``model_predictions`` schema.

    ``encode`` turns a list or Series of texts into the embedding matrix the model was
    trained on. It defaults to the project's multilingual encoder.
    """
    if encode is None:
        from src.modelling.embedding_model import encode_reviews as encode

    model = artifact["model"]
    classes = [str(name) for name in model.classes_]
    unknown = sorted(set(classes) - set(CATEGORIES))
    if unknown:
        raise ValueError(f"The model predicts categories the app does not know: {unknown}")

    embeddings = encode(reviews["review_text"])
    probabilities = model.predict_proba(embeddings)
    if probabilities.shape != (len(reviews), len(classes)):
        raise ValueError("The model returned probabilities in an unexpected shape.")

    best = probabilities.argmax(axis=1)
    out = pd.DataFrame({
        "review_id": reviews["review_id"].astype(str).to_numpy(),
        "predicted_category": np.array(classes)[best],
        "confidence": probabilities.max(axis=1),
    })
    for position, name in enumerate(classes):
        out[probability_column(name)] = probabilities[:, position]
    out["model_name"] = artifact.get("name", "final_model")
    out["predicted_at"] = predicted_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return out[PREDICTION_COLUMNS]


def check_predictions(predictions: pd.DataFrame, expected_ids) -> list[str]:
    """Problems with a predictions table. An empty list means it is fine."""
    problems = []
    expected = set(map(str, expected_ids))
    if list(predictions.columns) != PREDICTION_COLUMNS:
        problems.append("columns do not match the predictions schema")
    if not predictions["review_id"].is_unique:
        problems.append("a review_id has more than one prediction")
    if set(predictions["review_id"]) != expected:
        problems.append("predicted reviews are not exactly the unlabelled reviews")
    probability_columns = [probability_column(name) for name in CATEGORIES]
    present = [column for column in probability_columns if column in predictions.columns]
    if present and not np.allclose(predictions[present].sum(axis=1), 1.0, atol=1e-6):
        problems.append("probabilities do not add up to 1")
    if not predictions["predicted_category"].isin(CATEGORIES).all():
        problems.append("a predicted category is not one of the 7 categories")
    if not predictions["confidence"].between(0, 1).all():
        problems.append("a confidence is outside 0 to 1")
    return problems

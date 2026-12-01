"""Cached access to the final classifier and its multilingual sentence encoder."""

from pathlib import Path

import joblib
import streamlit as st

from app.utils.data_loader import get_project_root

MODEL_PATH = get_project_root() / "models" / "final_model.joblib"


@st.cache_resource(show_spinner="Loading the review classification model...")
def load_model_artifact() -> dict:
    """Load the saved deployment artifact once per Streamlit server process."""
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Saved model not found: {MODEL_PATH}")

    artifact = joblib.load(MODEL_PATH)
    required = {"model", "labels", "name", "encoder"}
    missing = required.difference(artifact)
    if missing:
        raise ValueError(f"The saved model artifact is missing keys: {sorted(missing)}")
    return artifact


@st.cache_resource(show_spinner="Loading multilingual text encoder...")
def load_text_encoder(model_name: str):
    """Load and cache the SentenceTransformer encoder named in the model artifact."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(model_name)


def predict_category_probabilities(review_texts):
    """Return category predictions and probabilities for a sequence of validated texts."""
    import numpy as np

    artifact = load_model_artifact()
    encoder = load_text_encoder(artifact["encoder"])
    texts = [str(text) for text in review_texts]

    embeddings = encoder.encode(
        texts,
        batch_size=32,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    if not np.isfinite(embeddings).all():
        raise ValueError("The text encoder returned invalid numerical values.")

    probabilities = artifact["model"].predict_proba(embeddings)
    classes = [str(category) for category in artifact["model"].classes_]
    best_positions = probabilities.argmax(axis=1)

    results = []
    for row_index, position in enumerate(best_positions):
        results.append(
            {
                "predicted_category": classes[position],
                "confidence": float(probabilities[row_index, position]),
                "probabilities": {
                    category: float(probabilities[row_index, class_index])
                    for class_index, category in enumerate(classes)
                },
            }
        )
    return results

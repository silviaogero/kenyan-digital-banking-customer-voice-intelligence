"""Multilingual sentence-embedding classification model."""

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression


EMBEDDING_MODEL_NAME = (
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)


def encode_reviews(texts, model=None, batch_size=32):
    """Convert review text into multilingual sentence embeddings."""

    if model is None:
        model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    clean_texts = (
        texts.fillna("").astype(str).tolist()
        if hasattr(texts, "fillna")
        else [str(text) if text is not None else "" for text in texts]
    )

    embeddings = model.encode(
        clean_texts,
        batch_size=batch_size,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain invalid numerical values.")

    return embeddings


def build_embedding_classifier():
    """Build a class-balanced Logistic Regression classifier."""

    return LogisticRegression(
        class_weight="balanced",
        max_iter=3000,
        random_state=42,
    )
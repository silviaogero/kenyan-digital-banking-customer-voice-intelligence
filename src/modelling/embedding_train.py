"""Run multilingual sentence-embedding classification experiments."""

import pandas as pd
from sklearn.base import clone
from sklearn.metrics import f1_score

from src.modelling.embedding_model import (
    EMBEDDING_MODEL_NAME,
    build_embedding_classifier,
    encode_reviews,
)
from src.modelling.splits import make_cv_splits


def run_embedding_cross_validation(data, n_splits=5):
    """Evaluate multilingual embeddings using shared group-aware CV folds."""

    data = data.reset_index(drop=True).copy()

    labels = sorted(data["primary_category"].unique())
    folds = make_cv_splits(data, n_splits=n_splits)

    print(f"Reviews: {len(data)}")
    print(f"Categories: {len(labels)}")
    print(f"Cross-validation folds: {len(folds)}")
    print(f"Embedding model: {EMBEDDING_MODEL_NAME}")

    # Encode development reviews only.
    embeddings = encode_reviews(data["content"])

    print(f"Embedding shape: {embeddings.shape}")

    fold_results = []
    prediction_results = []

    base_model = build_embedding_classifier()

    for fold_number, (train_indices, validation_indices) in enumerate(
        folds, start=1
    ):
        X_train = embeddings[train_indices]
        y_train = data.iloc[train_indices]["primary_category"]

        X_validation = embeddings[validation_indices]
        y_validation = data.iloc[validation_indices]["primary_category"]

        fitted_model = clone(base_model)
        fitted_model.fit(X_train, y_train)

        predictions = fitted_model.predict(X_validation)

        macro_f1 = f1_score(
            y_validation,
            predictions,
            labels=labels,
            average="macro",
            zero_division=0,
        )

        fold_results.append({
            "model": "Multilingual Embeddings + Balanced Logistic Regression",
            "fold": fold_number,
            "training_size": len(train_indices),
            "validation_size": len(validation_indices),
            "macro_f1": macro_f1,
        })

        prediction_results.extend(
            {
                "fold": fold_number,
                "actual": actual,
                "predicted": predicted,
            }
            for actual, predicted in zip(y_validation, predictions)
        )

        print(f"Fold {fold_number}: Macro-F1 = {macro_f1:.4f}")

    fold_results = pd.DataFrame(fold_results)
    prediction_results = pd.DataFrame(prediction_results)

    summary = (
        fold_results["macro_f1"]
        .agg(["mean", "std", "min", "max"])
        .to_frame()
        .T
    )

    summary.index = [
        "Multilingual Embeddings + Balanced Logistic Regression"
    ]

    summary.columns = [
        "mean_macro_f1",
        "std_macro_f1",
        "min_macro_f1",
        "max_macro_f1",
    ]

    print("\nEmbedding experiment summary:")
    print(summary)

    return fold_results, prediction_results, summary
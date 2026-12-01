"""Model metrics for the Sauti Insights Model information page.

The numbers describe the model trained on the development reviews and scored once on the
frozen test set. The saved ``final_model.joblib`` was retrained on all 1,500 labelled reviews,
so it has no held-out score of its own; these are the scores of its development-only twin.
"""

from __future__ import annotations

import numpy as np
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    precision_score,
    recall_score,
)


def _macro_f1(actual, predicted, labels) -> float:
    return float(f1_score(actual, predicted, labels=labels, average="macro", zero_division=0))


def build_metrics(y_true, y_pred, labels, model_name: str, n_boot: int = 1000, seed: int = 42) -> dict:
    """Test-set metrics as a plain dict that can be written to JSON.

    The 95% interval for macro-F1 resamples the test reviews ``n_boot`` times, in the same way
    as notebook 10.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    labels = list(labels)

    summary = {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": _macro_f1(y_true, y_pred, labels),
        "weighted_f1": float(f1_score(y_true, y_pred, labels=labels, average="weighted", zero_division=0)),
        "macro_precision": float(precision_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
        "macro_recall": float(recall_score(y_true, y_pred, labels=labels, average="macro", zero_division=0)),
    }

    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(y_true), len(y_true))
        boot.append(_macro_f1(y_true[pick], y_pred[pick], labels))
    low, high = np.percentile(boot, [2.5, 97.5])

    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, zero_division=0
    )
    per_class = {
        label: {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
        }
        for i, label in enumerate(labels)
    }

    return {
        "model_name": model_name,
        "evaluated_on": f"frozen test set of {len(y_true)} reviews",
        "test_size": int(len(y_true)),
        "categories": labels,
        "summary": summary,
        "macro_f1_95_interval": [float(low), float(high)],
        "per_class": per_class,
        "confusion_matrix": {
            "labels": labels,
            "rows_are": "actual",
            "columns_are": "predicted",
            "counts": confusion_matrix(y_true, y_pred, labels=labels).tolist(),
        },
        "notes": [
            "Scores come from the model trained on the development reviews only.",
            "The saved final model was retrained on all 1,500 labelled reviews and has no separate held-out score.",
            "Small categories have very few test reviews, so their scores are noisy.",
        ],
    }

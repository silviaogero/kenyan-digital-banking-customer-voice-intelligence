"""Evaluation metrics for banking review classification."""

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)


def evaluate_model(model, X_test, y_test, labels):
    """Evaluate a fitted model and return its classification results."""

    predictions = model.predict(X_test)

    summary = {
        "accuracy": accuracy_score(y_test, predictions),
        "macro_f1": f1_score(
            y_test,
            predictions,
            labels=labels,
            average="macro",
            zero_division=0,
        ),
        "weighted_f1": f1_score(
            y_test,
            predictions,
            labels=labels,
            average="weighted",
            zero_division=0,
        ),
        "macro_precision": precision_score(
            y_test,
            predictions,
            labels=labels,
            average="macro",
            zero_division=0,
        ),
        "macro_recall": recall_score(
            y_test,
            predictions,
            labels=labels,
            average="macro",
            zero_division=0,
        ),
    }

    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0,
    )

    per_class = pd.DataFrame(report).T
    per_class = per_class.loc[labels]

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=labels,
    )

    confusion = pd.DataFrame(
        matrix,
        index=labels,
        columns=labels,
    )

    return summary, per_class, confusion
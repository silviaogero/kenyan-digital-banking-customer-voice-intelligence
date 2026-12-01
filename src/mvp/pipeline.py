"""Minimum viable product (MVP): a majority baseline and a TF-IDF + Logistic Regression classifier.

Proposal section 5.2 asks the MVP for a majority-class baseline, a TF-IDF and Logistic
Regression model, Macro F1 and a confusion matrix, and a way to classify a new review.

The MVP uses the 60 manually annotated reviews (20 per app). With 60 reviews and some
categories having one or two examples, a normal train/test split would leave a handful of
test reviews and mean very little. Instead every review is predicted by a model that never
saw it, or any review with the same text (leave-one-group-out). The 60 predictions are then
scored together. The confidence interval shows how uncertain such a small sample is.

The models are the same ones used in the full project (``src/modelling``), so the MVP is a
scaled-down run of the real pipeline and not a separate experiment.
"""

from __future__ import annotations

import contextlib
import io
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.metrics import classification_report, confusion_matrix, f1_score
from sklearn.model_selection import LeaveOneGroupOut, train_test_split

from src.config import LABELLED_DIR, MODELS_DIR, RANDOM_STATE, RECONCILED_CATEGORIES
from src.modelling.baseline import build_majority_baseline
from src.modelling.data import validate_dataset
from src.modelling.model_pipeline import build_models
from src.modelling.splits import normalise_review_text

MVP_ANNOTATED_CSV = LABELLED_DIR / "mvp_data_annotated_sample_60.csv"
MVP_MODEL_JOBLIB = MODELS_DIR / "mvp_model.joblib"
B0 = "B0 Majority-class baseline"
B1 = "B1 Word TF-IDF + Logistic Regression"
TARGET = "primary_category"
TEXT = "content"


# --------------------------------------------------------------------------- #
# Data
# --------------------------------------------------------------------------- #
def load_mvp_dataset(path=MVP_ANNOTATED_CSV) -> pd.DataFrame:
    """Load the annotated MVP sample and stop if it is not ready for modelling.

    The file must be a comma-separated UTF-8 CSV with a label for every review. If it was
    re-saved from Excel as "Text (tab delimited)" or in an old Windows encoding, the columns
    will not be found and the emoji text would be damaged, so this raises a clear error.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"MVP dataset not found: {path}")
    try:
        data = pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError(f"{path.name} is not UTF-8. In Excel use 'CSV UTF-8 (Comma delimited)'.") from error
    if TARGET not in data.columns:
        raise ValueError(f"{path.name} has no '{TARGET}' column. Was it saved as tab-delimited? "
                         "Use 'CSV UTF-8 (Comma delimited)'.")
    unlabelled = int(data[TARGET].isna().sum())
    if unlabelled:
        raise ValueError(f"{unlabelled} of {len(data)} MVP reviews have no label yet.")
    with contextlib.redirect_stdout(io.StringIO()):  # validate_dataset prints a summary
        return validate_dataset(data, RECONCILED_CATEGORIES)


def review_groups(data: pd.DataFrame) -> np.ndarray:
    """Reviews with the same text (ignoring case and spacing) form one group."""
    return normalise_review_text(data).to_numpy()


# --------------------------------------------------------------------------- #
# Evaluation
# --------------------------------------------------------------------------- #
def leave_one_group_out_predictions(model, texts, labels, groups) -> np.ndarray:
    """Predict every review with a model trained on all other groups."""
    texts, labels = np.asarray(texts, dtype=object), np.asarray(labels, dtype=object)
    predictions = np.empty(len(labels), dtype=object)
    for train, test in LeaveOneGroupOut().split(texts, labels, groups):
        fitted = clone(model).fit(texts[train], labels[train])
        predictions[test] = fitted.predict(texts[test])
    return predictions


def present_labels(actual) -> list:
    """Categories that actually occur in ``actual``, in the project's fixed order."""
    present = set(actual)
    return [label for label in RECONCILED_CATEGORIES if label in present]


def score_predictions(actual, predicted) -> dict:
    """Accuracy, Macro F1 and weighted F1. Macro F1 averages over the categories present."""
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    labels = present_labels(actual)
    return {
        "accuracy": float((actual == predicted).mean()),
        "macro_f1": float(f1_score(actual, predicted, labels=labels, average="macro", zero_division=0)),
        "weighted_f1": float(f1_score(actual, predicted, labels=labels, average="weighted", zero_division=0)),
    }


def bootstrap_macro_f1(actual, predicted, groups, n_resamples: int = 1000, seed: int = RANDOM_STATE):
    """95% interval for Macro F1, resampling whole text-groups so duplicates stay together."""
    actual, predicted, groups = np.asarray(actual), np.asarray(predicted), np.asarray(groups)
    members = {g: np.flatnonzero(groups == g) for g in np.unique(groups)}
    keys = list(members)
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(n_resamples):
        picked = np.concatenate([members[keys[i]] for i in rng.integers(0, len(keys), len(keys))])
        labels = present_labels(actual[picked])
        values.append(f1_score(actual[picked], predicted[picked], labels=labels, average="macro", zero_division=0))
    low, high = np.percentile(values, [2.5, 97.5])
    return float(low), float(high)


def run_mvp_experiment(data: pd.DataFrame, n_resamples: int = 1000) -> dict:
    """Score the majority baseline and the TF-IDF + Logistic Regression model.

    Returns a dict with ``results`` (one row per model), ``per_class`` and ``confusion``
    for the TF-IDF model, and ``predictions`` (one row per review).
    """
    texts, actual, groups = data[TEXT].astype(str).to_numpy(), data[TARGET].to_numpy(), review_groups(data)
    models = {B0: build_majority_baseline(), B1: build_models()[B1]}

    rows, predictions = [], {"reviewId": data["reviewId"].to_numpy(), "actual": actual}
    for name, model in models.items():
        predicted = leave_one_group_out_predictions(model, texts, actual, groups)
        predictions[name] = predicted
        low, high = bootstrap_macro_f1(actual, predicted, groups, n_resamples)
        rows.append({"model": name, **score_predictions(actual, predicted),
                     "macro_f1_low": low, "macro_f1_high": high})

    labels = present_labels(actual)
    predicted_b1 = predictions[B1]
    report = pd.DataFrame(classification_report(actual, predicted_b1, labels=labels,
                                                output_dict=True, zero_division=0)).T.loc[labels]
    confusion = pd.DataFrame(confusion_matrix(actual, predicted_b1, labels=labels), index=labels, columns=labels)
    return {"results": pd.DataFrame(rows), "per_class": report, "confusion": confusion,
            "predictions": pd.DataFrame(predictions), "labels": labels}


def scale_up_table(mvp_data: pd.DataFrame, reconciled: pd.DataFrame, sizes=(300,), n_resamples: int = 1000,
                   seed: int = RANDOM_STATE) -> pd.DataFrame:
    """The same MVP evaluation on more labelled reviews, to show what extra labels buy.

    Rows: the 60-review MVP sample, a random subset of the reconciled data for each size in
    ``sizes`` (the proposal's MVP target is about 300), and all reconciled reviews.
    """
    subsets = [("MVP sample", mvp_data)]
    for size in sizes:
        subset, _ = train_test_split(reconciled, train_size=size, stratify=reconciled[TARGET], random_state=seed)
        subsets.append((f"Random subset of {size} reconciled reviews", subset.reset_index(drop=True)))
    subsets.append((f"All {len(reconciled):,} reconciled reviews", reconciled.reset_index(drop=True)))

    rows = []
    for name, subset in subsets:
        result = run_mvp_experiment(subset, n_resamples)["results"].set_index("model")
        rows.append({
            "data": name, "reviews": len(subset),
            "majority_macro_f1": result.loc[B0, "macro_f1"],
            "tfidf_lr_macro_f1": result.loc[B1, "macro_f1"],
            "tfidf_lr_low": result.loc[B1, "macro_f1_low"], "tfidf_lr_high": result.loc[B1, "macro_f1_high"],
            "tfidf_lr_accuracy": result.loc[B1, "accuracy"],
        })
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Classify a new review
# --------------------------------------------------------------------------- #
def train_mvp_model(data: pd.DataFrame):
    """Fit the TF-IDF + Logistic Regression model on all MVP reviews."""
    return build_models()[B1].fit(data[TEXT].astype(str), data[TARGET])


def predict_review(model, text: str, top_k: int = 3) -> dict:
    """Classify one review: the predicted category and the ``top_k`` most likely categories.

    The probabilities come from a model trained on very few reviews, so treat them as a
    rough guide to ranking, not as reliable percentages.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Enter some review text to classify.")
    probabilities = model.predict_proba([text])[0]
    order = np.argsort(probabilities)[::-1]
    ranked = [(str(model.classes_[i]), float(probabilities[i])) for i in order]
    return {"category": ranked[0][0], "confidence": ranked[0][1], "top": ranked[:top_k], "all": dict(ranked)}


def save_mvp_model(model, data: pd.DataFrame, path=MVP_MODEL_JOBLIB) -> Path:
    """Save the model with a note about what it was trained on."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "classes": list(model.classes_), "trained_on_reviews": len(data),
                 "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "note": "MVP model trained on the 60-review annotated sample"}, path)
    return path


def load_mvp_model(path=MVP_MODEL_JOBLIB):
    """Load a saved MVP model. Returns the fitted pipeline."""
    return joblib.load(path)["model"]

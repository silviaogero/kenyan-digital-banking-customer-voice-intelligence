"""Automatic quality check of finished annotation batches (no human review needed).

    python -m scripts.check_label_quality --batch 2 --batch 3

For each batch it reports, and saves to reports/label_quality_batch_N.csv:
  - agreement between the annotators' labels and a model trained only on the reconciled 1,200,
    next to the same model's cross-validated agreement on the 1,200 itself (the yardstick);
  - confident disagreements: reviews where the model gives another class probability >= 0.6;
  - rule flags: positive label with a 1-2 star rating, a problem label with a 5-star rating;
  - reviews whose text also appears elsewhere with a different label.
Nothing is changed. Targeted batches are expected to agree less than random reviews, so
read the batch rate against the 1,200 rate rather than against 100%.
"""

import argparse

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline

from src.config import LABELLED_DIR, PROJECT_ROOT
from src.modelling.annotation_io import finalise, read_completed
from src.modelling.data import load_reconciled_dataset
from src.modelling.model_pipeline import build_word_vectorizer
from src.modelling.splits import normalise_review_text

CONFIDENT = 0.6


def make_model():
    return Pipeline([("tfidf", build_word_vectorizer()),
                     ("clf", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42))])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--batch", type=int, action="append", required=True)
    args = parser.parse_args()

    base = load_reconciled_dataset()
    base_text = base["content"].fillna("").astype(str)
    base["key"] = normalise_review_text(base)
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    oof = cross_val_predict(make_model(), base_text, base["primary_category"], cv=cv)
    print(f"Yardstick: model agrees with the reconciled labels on {np.mean(oof == base['primary_category']):.1%} "
          f"of the 1,200 (cross-validated)\n")
    model = make_model().fit(base_text, base["primary_category"])
    reports = PROJECT_ROOT / "reports"
    reports.mkdir(exist_ok=True)

    for number in args.batch:
        files = sorted(LABELLED_DIR.glob(f"annotation_batch_{number}_completed*.xlsx"))
        batch = pd.read_csv(LABELLED_DIR / f"next_annotation_batch_{number}.csv", encoding="utf-8-sig")
        data = finalise(read_completed(files), batch)
        text = data["content"].fillna("").astype(str)
        proba = model.predict_proba(text)
        classes = list(model.classes_)
        label = data["primary_category"].astype(str).to_numpy()
        own = np.array([proba[i, classes.index(c)] if c in classes else 0.0 for i, c in enumerate(label)])
        guess = np.array(classes)[proba.argmax(axis=1)]
        top = proba.max(axis=1)
        data["model_label"], data["model_prob"], data["prob_of_label"] = guess, top.round(2), own.round(2)
        data["confident_disagreement"] = (guess != label) & (top >= CONFIDENT)
        score = data["score"].astype(float)

        data["flag_positive_low_star"] = (label == "POSITIVE_EXPERIENCE") & (score <= 2)
        data["flag_problem_5_star"] = (~np.isin(label, ["POSITIVE_EXPERIENCE", "OTHER / UNCLEAR"])) & (score == 5)
        key = normalise_review_text(data)
        seen = pd.concat([base[["key", "primary_category"]],
                          pd.DataFrame({"key": key, "primary_category": data["primary_category"]})])
        conflict = seen.groupby("key")["primary_category"].nunique()
        data["flag_conflicting_duplicate"] = key.map(conflict).fillna(1).to_numpy() > 1
        print(f"Batch {number}: {len(data)} reviews")
        print(f"  model agrees with annotators on {np.mean(guess == label):.1%}")
        for col in ["confident_disagreement", "flag_positive_low_star", "flag_problem_5_star", "flag_conflicting_duplicate"]:
            print(f"  {col}: {int(data[col].sum())}")
        pairs = data[data["confident_disagreement"]].groupby(["primary_category", "model_label"]).size()
        if len(pairs):
            print("  most common confident disagreements (annotator -> model):")
            print(pairs.sort_values(ascending=False).head(5).to_string())
        flagged = data[data[["confident_disagreement", "flag_positive_low_star", "flag_problem_5_star",
                             "flag_conflicting_duplicate"]].any(axis=1)]
        out = reports / f"label_quality_batch_{number}.csv"
        flagged.drop(columns=["secondary_category"], errors="ignore").to_csv(out, index=False, encoding="utf-8-sig")
        print(f"  {len(flagged)} flagged reviews saved to reports/{out.name}\n")


if __name__ == "__main__":
    main()

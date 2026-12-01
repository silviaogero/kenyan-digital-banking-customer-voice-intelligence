"""Write data/deployment/model_predictions.csv for the reviews that have no human label.

Usage, from the project root::

    python -m scripts.predict_deployment_data

Reads historical_reviews.csv and human_labels.csv (never changes them), runs the saved final
model on every review without a human label, and writes one prediction per review. Nothing is
written unless every check on the predictions passes. Encoding about 15,000 reviews takes
several minutes on a CPU.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import joblib
import pandas as pd

from src.deployment.predict import check_predictions, predict_reviews, select_unlabelled

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dir", default=str(PROJECT_ROOT / "data" / "deployment"))
    parser.add_argument("--model", default=str(PROJECT_ROOT / "models" / "final_model.joblib"))
    args = parser.parse_args()

    directory = Path(args.dir)
    reviews = pd.read_csv(directory / "historical_reviews.csv", dtype={"review_id": str})
    labels = pd.read_csv(directory / "human_labels.csv", dtype={"review_id": str})
    todo = select_unlabelled(reviews, labels)
    print(f"{len(reviews):,} reviews, {len(labels):,} human-labelled, {len(todo):,} to predict")

    artifact = joblib.load(args.model)
    print(f"Model: {artifact.get('name', 'final_model')}")
    predictions = predict_reviews(todo, artifact)

    problems = check_predictions(predictions, todo["review_id"])
    if problems:
        print("\nPredictions were not written:")
        for problem in problems:
            print(" -", problem)
        return 1

    predictions.to_csv(directory / "model_predictions.csv", index=False, encoding="utf-8")
    print(f"\nWrote {len(predictions):,} predictions to {directory / 'model_predictions.csv'}")
    print((predictions["predicted_category"].value_counts(normalize=True) * 100).round(1).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())

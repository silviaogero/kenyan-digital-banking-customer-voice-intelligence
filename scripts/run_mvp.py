"""Run the MVP evaluation: majority baseline vs TF-IDF + Logistic Regression on the 60 annotated reviews.

    python -m scripts.run_mvp                  # evaluate and write reports/mvp_*.csv
    python -m scripts.run_mvp --scale-up       # also compare 60, 300 and all reconciled reviews (about a minute)
    python -m scripts.run_mvp --save-model     # also save models/mvp_model.joblib (not for the app, see below)

The 60-review model is a demonstration of the workflow. It is too weak to put in the app:
use models/final_model.joblib (notebook 10) for classifying new reviews there.
"""

import argparse

import pandas as pd

from src.config import REPORTS_DIR
from src.modelling.data import load_reconciled_dataset
from src.mvp import pipeline as mvp


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--scale-up", action="store_true", help="also compare 60, 300 and all reconciled reviews")
    parser.add_argument("--save-model", action="store_true", help="save the 60-review model to models/mvp_model.joblib")
    args = parser.parse_args()

    data = mvp.load_mvp_dataset()
    print(f"MVP reviews: {len(data)}   categories: {data[mvp.TARGET].nunique()}")
    print(data[mvp.TARGET].value_counts().to_string())

    result = mvp.run_mvp_experiment(data)
    REPORTS_DIR.mkdir(exist_ok=True)
    result["results"].to_csv(REPORTS_DIR / "mvp_results.csv", index=False)
    result["per_class"].to_csv(REPORTS_DIR / "mvp_per_class.csv")
    result["confusion"].to_csv(REPORTS_DIR / "mvp_confusion_matrix.csv")
    print("\n" + result["results"].round(3).to_string(index=False))
    print("\nPer category (TF-IDF + Logistic Regression):\n" + result["per_class"].round(2).to_string())

    if args.scale_up:
        table = mvp.scale_up_table(data, load_reconciled_dataset())
        table.to_csv(REPORTS_DIR / "mvp_scale_up.csv", index=False)
        print("\nMore labels:\n" + table.round(3).to_string(index=False))

    if args.save_model:
        print("\nSaved:", mvp.save_mvp_model(mvp.train_mvp_model(data), data))
    print("\nWrote reports/mvp_results.csv, mvp_per_class.csv, mvp_confusion_matrix.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

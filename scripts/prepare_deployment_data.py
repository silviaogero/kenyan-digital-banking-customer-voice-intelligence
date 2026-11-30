"""Build the Sauti Insights deployment tables from the review corpus.

Usage, from the project root::

    python -m scripts.prepare_deployment_data --source path/to/reviews.csv

Reads the review corpus (never changes it), takes the human labels from the modelling data
loader, cleans and validates everything, and writes:

    data/deployment/historical_reviews.csv   review_id, app_name, review_text, rating, review_date
    data/deployment/human_labels.csv         review_id, category, label_source
    reports/deployment_data_checks.csv       result of every validation check
    reports/deployment_rejected_reviews.csv  records that were dropped, and why

The data files are written only when every check passes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from src.deployment.prepare import build_labels, clean_reviews, run_checks, to_canonical

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_human_labels() -> pd.DataFrame:
    """All human-annotated reviews: the development and the frozen test reviews."""
    from src.modelling.data import load_modelling_dataset

    development, test = load_modelling_dataset()
    return pd.concat([development, test], ignore_index=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--source", required=True, help="CSV file with the review corpus")
    parser.add_argument("--out", default=str(PROJECT_ROOT / "data" / "deployment"),
                        help="folder for the deployment tables")
    parser.add_argument("--reports", default=str(PROJECT_ROOT / "reports"),
                        help="folder for the check and rejection reports")
    args = parser.parse_args()

    source = Path(args.source).resolve()
    out_dir = Path(args.out).resolve()
    reports_dir = Path(args.reports).resolve()
    if source.is_relative_to(out_dir):
        parser.error("--out must not contain the source file; the raw data must stay unchanged")

    raw = pd.read_csv(source, dtype=str, encoding="utf-8-sig")
    print(f"Read {len(raw):,} rows from {source.name}")

    reviews, rejected = clean_reviews(to_canonical(raw))
    labels = build_labels(load_human_labels())
    checks = run_checks(reviews, labels)

    reports_dir.mkdir(parents=True, exist_ok=True)
    checks.to_csv(reports_dir / "deployment_data_checks.csv", index=False, encoding="utf-8")
    rejected.to_csv(reports_dir / "deployment_rejected_reviews.csv", index=False, encoding="utf-8")

    print(f"Kept {len(reviews):,} reviews, rejected {len(rejected):,}")
    if len(rejected):
        print(rejected["reject_reason"].value_counts().to_string())
    print(reviews["app_name"].value_counts().to_string())
    print(f"Human labels: {len(labels):,}")
    print(checks.to_string(index=False))

    if not checks["passed"].all():
        print("\nAt least one check failed, so no deployment data was written. "
              "See reports/deployment_data_checks.csv.")
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    reviews.to_csv(out_dir / "historical_reviews.csv", index=False, encoding="utf-8")
    labels.to_csv(out_dir / "human_labels.csv", index=False, encoding="utf-8")
    print(f"\nWrote historical_reviews.csv and human_labels.csv to {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

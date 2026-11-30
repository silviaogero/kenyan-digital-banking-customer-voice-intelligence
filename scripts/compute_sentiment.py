"""Write data/deployment/review_sentiment.csv from historical_reviews.csv.

Usage, from the project root::

    python -m scripts.compute_sentiment            # rating-based and VADER text-based
    python -m scripts.compute_sentiment --no-text  # rating-based only (no VADER needed)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from src.deployment.sentiment import build_sentiment

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--dir", default=str(PROJECT_ROOT / "data" / "deployment"))
    parser.add_argument("--no-text", action="store_true", help="skip the VADER text score")
    args = parser.parse_args()

    directory = Path(args.dir)
    reviews = pd.read_csv(directory / "historical_reviews.csv", dtype={"review_id": str})
    try:
        sentiment = build_sentiment(reviews, include_text=not args.no_text)
    except ImportError as error:
        print(error)
        return 1
    sentiment.to_csv(directory / "review_sentiment.csv", index=False)
    print(f"Wrote {len(sentiment):,} rows to {directory / 'review_sentiment.csv'}")
    print(sentiment["sentiment_rating"].value_counts(dropna=False).to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())

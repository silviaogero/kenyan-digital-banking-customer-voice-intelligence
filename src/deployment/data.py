"""Load the deployment tables for the Streamlit app.

Usage in the app::

    from src.deployment.data import load_deployment_data

    @st.cache_data
    def get_data():
        return load_deployment_data()
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.deployment.schema import (
    CATEGORY_SOURCE_HUMAN,
    CATEGORY_SOURCE_MODEL,
    CATEGORY_SOURCE_NONE,
)

DEPLOYMENT_DIR = Path(__file__).resolve().parents[2] / "data" / "deployment"

OUTPUT_COLUMNS = [
    "review_id", "app_name", "review_text", "rating", "review_date",
    "category", "category_source", "confidence",
    "sentiment_rating", "sentiment_text", "sentiment_score",
]


# The three apps cover different periods: KCB starts on 2025-02-28 and MCo-opCash ends on
# 2026-10-13. Comparing apps is fair only inside the dates all three share.
COMMON_WINDOW_START = "2025-02-28"
COMMON_WINDOW_END = "2026-10-13"


def common_window(data: pd.DataFrame) -> tuple[pd.Timestamp, pd.Timestamp]:
    """The dates every app covers: the latest first review to the earliest last review."""
    per_app = data.groupby("app_name")["review_date"].agg(["min", "max"])
    return per_app["min"].max(), per_app["max"].min()


def filter_common_window(
    data: pd.DataFrame, start: str = COMMON_WINDOW_START, end: str = COMMON_WINDOW_END
) -> pd.DataFrame:
    """Keep only reviews from ``start`` to ``end``, both days included, for fair app comparisons."""
    dates = pd.to_datetime(data["review_date"])
    return data[(dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end))].reset_index(drop=True)


def load_deployment_data(directory=DEPLOYMENT_DIR) -> pd.DataFrame:
    """One row per historical review, with its category and where that category came from.

    A human label always wins over a model prediction. ``category_source`` is
    ``human_annotated``, ``model_prediction`` or ``unlabelled``; ``confidence`` is filled only
    for model predictions.
    """
    directory = Path(directory)
    reviews = pd.read_csv(
        directory / "historical_reviews.csv", dtype={"review_id": str}, parse_dates=["review_date"]
    )
    labels = pd.read_csv(directory / "human_labels.csv", dtype={"review_id": str})
    merged = reviews.merge(
        labels[["review_id", "category"]].rename(columns={"category": "human_category"}),
        on="review_id",
        how="left",
    )

    predictions_file = directory / "model_predictions.csv"
    if predictions_file.exists():
        predictions = pd.read_csv(
            predictions_file,
            dtype={"review_id": str},
            usecols=["review_id", "predicted_category", "confidence"],
        )
        merged = merged.merge(predictions, on="review_id", how="left")
    else:
        merged["predicted_category"] = pd.NA
        merged["confidence"] = float("nan")

    sentiment_file = directory / "review_sentiment.csv"
    if sentiment_file.exists():
        sentiment = pd.read_csv(sentiment_file, dtype={"review_id": str})
        merged = merged.merge(sentiment, on="review_id", how="left")
    else:
        merged["sentiment_rating"] = pd.NA
        merged["sentiment_text"] = pd.NA
        merged["sentiment_score"] = float("nan")

    has_human = merged["human_category"].notna()
    has_prediction = merged["predicted_category"].notna()

    merged["category"] = merged["human_category"].where(has_human, merged["predicted_category"])
    merged["category_source"] = CATEGORY_SOURCE_NONE
    merged.loc[has_prediction & ~has_human, "category_source"] = CATEGORY_SOURCE_MODEL
    merged.loc[has_human, "category_source"] = CATEGORY_SOURCE_HUMAN
    merged.loc[~(has_prediction & ~has_human), "confidence"] = float("nan")

    return merged[OUTPUT_COLUMNS]

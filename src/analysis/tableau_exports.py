"""Build, validate and save the six Tableau-ready CSV files for EDA questions 1 to 3.

The building blocks come from ``eda_prep`` and ``eda_tables``, so the notebook and
``scripts/export_tableau.py`` always use the same logic.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.analysis.eda_prep import (
    prepare_annotated_reviews,
    prepare_rating_analysis,
    prepare_review_data,
)
from src.analysis.eda_tables import (
    build_category_by_app_summary,
    build_category_rating_export,
    compute_category_ratings,
    compute_monthly_trends,
    compute_negative_rating_summary,
)
from src.config import PROCESSED_DIR

EXPECTED_SCHEMAS = {
    "eda_q1_cleaned_reviews.csv": [
        "reviewId", "content", "content_emoji_text", "score", "thumbsUpCount", "at",
        "replyContent", "repliedAt", "appVersion", "app_name", "review_length",
        "year", "month", "year_month", "satisfaction",
    ],
    "eda_q1_monthly_trends.csv": [
        "year_month", "app_name", "total_reviews", "average_rating", "negative_reviews",
        "neutral_reviews", "positive_reviews", "negative_percentage", "neutral_percentage",
        "positive_percentage",
    ],
    "eda_q2_cleaned_annotations.csv": [
        "reviewId", "app_name", "at", "score", "content", "primary_category",
        "secondary_category", "review_length", "appVersion", "thumbsUpCount", "experience_group",
    ],
    "eda_q2_category_by_app_summary.csv": [
        "app_name", "primary_category", "experience_group", "review_count", "pct_of_app_reviews",
    ],
    "eda_q3_cleaned_ratings.csv": [
        "reviewId", "app_name", "at", "score", "content", "primary_category",
        "secondary_category", "review_length", "appVersion", "thumbsUpCount",
        "experience_group", "rating_group", "is_negative",
    ],
    "eda_q3_category_rating_summary.csv": [
        "primary_category", "review_count", "average_rating", "median_rating",
        "negative_reviews", "negative_rating_percentage",
    ],
}

NUMERIC_COLUMNS = {
    "eda_q1_monthly_trends.csv": [
        "total_reviews", "average_rating", "negative_reviews", "neutral_reviews",
        "positive_reviews", "negative_percentage", "neutral_percentage", "positive_percentage",
    ],
    "eda_q2_category_by_app_summary.csv": ["review_count", "pct_of_app_reviews"],
    "eda_q3_cleaned_ratings.csv": ["score", "is_negative"],
    "eda_q3_category_rating_summary.csv": [
        "review_count", "average_rating", "median_rating", "negative_reviews",
        "negative_rating_percentage",
    ],
}


def build_q1_exports(df: pd.DataFrame) -> dict:
    """Row-level reviews with dates and satisfaction, plus monthly trends by app."""
    df_q1 = prepare_review_data(df)
    trends = compute_monthly_trends(df_q1)
    trends["year_month"] = trends["year_month"].astype(str)
    pct_cols = ["negative_percentage", "neutral_percentage", "positive_percentage"]
    trends["average_rating"] = trends["average_rating"].round(2)
    trends[pct_cols] = trends[pct_cols].round(2)
    return {"eda_q1_cleaned_reviews.csv": df_q1, "eda_q1_monthly_trends.csv": trends}


def build_q2_exports(df: pd.DataFrame, df_annot: pd.DataFrame) -> dict:
    """Annotated reviews with experience groups, plus the category-by-app summary."""
    df_q2 = prepare_annotated_reviews(df, df_annot)
    return {
        "eda_q2_cleaned_annotations.csv": df_q2,
        "eda_q2_category_by_app_summary.csv": build_category_by_app_summary(df_q2),
    }


def build_q3_exports(df_q2: pd.DataFrame) -> dict:
    """Rated reviews with rating groups, plus the per-category rating summary."""
    df_q3 = prepare_rating_analysis(df_q2)
    summary = build_category_rating_export(
        compute_category_ratings(df_q3), compute_negative_rating_summary(df_q3), decimals=2
    )
    return {"eda_q3_cleaned_ratings.csv": df_q3, "eda_q3_category_rating_summary.csv": summary}


def build_all_exports(df: pd.DataFrame, df_annot: pd.DataFrame) -> dict:
    """All six export tables, keyed by file name."""
    q1 = build_q1_exports(df)
    q2 = build_q2_exports(df, df_annot)
    q3 = build_q3_exports(q2["eda_q2_cleaned_annotations.csv"])
    return {**q1, **q2, **q3}


def validate_exports(exports: dict) -> None:
    """Check file names, exact column order, non-empty tables and numeric columns."""
    if set(exports) != set(EXPECTED_SCHEMAS):
        raise ValueError("The generated Tableau datasets do not match the six expected export files.")
    for filename, dataset in exports.items():
        if dataset.empty:
            raise ValueError(f"Export dataset is empty: {filename}")
        expected = EXPECTED_SCHEMAS[filename]
        if dataset.columns.tolist() != expected:
            raise ValueError(
                f"Schema mismatch in {filename}.\nExpected: {expected}\n"
                f"Received: {dataset.columns.tolist()}"
            )
        for column in NUMERIC_COLUMNS.get(filename, []):
            if not pd.api.types.is_numeric_dtype(dataset[column]):
                raise TypeError(f"Column '{column}' in {filename} must contain numeric values.")


def save_exports(exports: dict, output_dir: Path = PROCESSED_DIR) -> list:
    """Write each table to ``output_dir`` as UTF-8 CSV. Returns the paths written."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for filename, dataset in exports.items():
        path = output_dir / filename
        dataset.to_csv(path, index=False, encoding="utf-8")
        paths.append(path)
    return paths

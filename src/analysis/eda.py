"""Reusable Exploratory Data Analysis (EDA) summary functions."""

from __future__ import annotations

import pandas as pd


def compute_monthly_review_volumes(
    df: pd.DataFrame,
    date_col: str = "at",
    app_col: str = "app_name",
) -> pd.DataFrame:
    """Return monthly review counts per app."""
    data = df.copy()
    data[date_col] = pd.to_datetime(data[date_col], errors="coerce")
    data = data.dropna(subset=[date_col])
    data["year_month"] = data[date_col].dt.to_period("M").astype(str)

    summary = (
        data.groupby(["year_month", app_col], as_index=False)
        .size()
        .rename(columns={"size": "review_count"})
        .sort_values(["year_month", app_col])
        .reset_index(drop=True)
    )
    return summary


def compute_average_rating_by_app(
    df: pd.DataFrame,
    app_col: str = "app_name",
    rating_col: str = "score",
) -> pd.DataFrame:
    """Return review count, mean rating, median rating, and std dev per app."""
    summary = (
        df.groupby(app_col, as_index=False)[rating_col]
        .agg(
            review_count="count",
            avg_rating="mean",
            median_rating="median",
            std_rating="std",
        )
        .sort_values("avg_rating", ascending=False)
        .reset_index(drop=True)
    )
    return summary


def compute_low_rating_share_by_app(
    df: pd.DataFrame,
    app_col: str = "app_name",
    rating_col: str = "score",
    low_ratings: tuple[int, ...] = (1, 2),
) -> pd.DataFrame:
    """Return count and percentage share of 1-2 star reviews per app."""
    data = df.copy()
    data["is_low_rating"] = data[rating_col].isin(low_ratings)

    summary = (
        data.groupby(app_col, as_index=False)
        .agg(
            total_reviews=(rating_col, "count"),
            low_rating_count=("is_low_rating", "sum"),
        )
    )
    summary["low_rating_share_pct"] = (
        summary["low_rating_count"] / summary["total_reviews"] * 100
    ).round(2)
    return summary.sort_values("low_rating_share_pct", ascending=False).reset_index(drop=True)


def compute_app_version_summary(
    df: pd.DataFrame,
    app_col: str = "app_name",
    version_col: str = "reviewCreatedVersion",
    rating_col: str = "score",
    min_reviews: int = 1,
) -> pd.DataFrame:
    """Return review counts, average rating, and 1-2 star share by app and version."""
    data = df.copy()
    data[version_col] = data[version_col].fillna("Unknown").astype(str)
    data["is_low_rating"] = data[rating_col].isin([1, 2])

    summary = (
        data.groupby([app_col, version_col], as_index=False)
        .agg(
            review_count=(rating_col, "count"),
            avg_rating=(rating_col, "mean"),
            low_rating_share_pct=("is_low_rating", lambda s: round(s.mean() * 100, 2)),
        )
    )
    summary = summary[summary["review_count"] >= min_reviews]
    return summary.sort_values([app_col, "review_count"], ascending=[True, False]).reset_index(drop=True)


def compute_category_distribution_by_app(
    df: pd.DataFrame,
    app_col: str = "app_name",
    category_col: str = "primary_category",
) -> pd.DataFrame:
    """Return review category counts and within-app percentage shares."""
    counts = (
        df.groupby([app_col, category_col], as_index=False)
        .size()
        .rename(columns={"size": "review_count"})
    )
    totals = counts.groupby(app_col)["review_count"].transform("sum")
    counts["share_pct"] = (counts["review_count"] / totals * 100).round(2)
    return counts.sort_values([app_col, "review_count"], ascending=[True, False]).reset_index(drop=True)


def compute_rating_distribution_by_category(
    df: pd.DataFrame,
    category_col: str = "primary_category",
    rating_col: str = "score",
) -> pd.DataFrame:
    """Return star-rating counts and within-category percentage shares."""
    counts = (
        df.groupby([category_col, rating_col], as_index=False)
        .size()
        .rename(columns={"size": "review_count"})
    )
    totals = counts.groupby(category_col)["review_count"].transform("sum")
    counts["share_pct"] = (counts["review_count"] / totals * 100).round(2)
    return counts.sort_values([category_col, rating_col]).reset_index(drop=True)
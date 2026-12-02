"""Summary tables for the three EDA questions.

Each function takes a prepared DataFrame (see ``eda_prep``) and returns a new DataFrame or dict.
Nothing here plots or writes to disk. The simple per-app summaries live in ``eda.py``.
"""

from __future__ import annotations

import pandas as pd
from scipy.stats import chi2_contingency

from src.analysis.eda_prep import SATISFACTION_ORDER


# --------------------------------------------------------------------------- #
# EDA 1: change over time
# --------------------------------------------------------------------------- #
def compute_monthly_average_rating(df: pd.DataFrame) -> pd.DataFrame:
    """Mean rating per month and app. Needs a ``year_month`` column."""
    out = df.groupby(["year_month", "app_name"])["score"].mean().reset_index(name="average_rating")
    out["year_month"] = out["year_month"].astype(str)
    return out


def compute_satisfaction_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Share of negative, neutral and positive reviews across all apps (percent)."""
    out = df["satisfaction"].value_counts(normalize=True).mul(100).reset_index()
    out.columns = ["satisfaction", "percentage"]
    return out


def compute_satisfaction_by_app(df: pd.DataFrame) -> pd.DataFrame:
    """Share of negative, neutral and positive reviews within each app (percent)."""
    return pd.crosstab(df["app_name"], df["satisfaction"], normalize="index") * 100


def compute_monthly_negative_share(df: pd.DataFrame) -> pd.DataFrame:
    """Reviews and 1-2 star reviews per month and app, with the negative percentage."""
    out = (
        df.groupby(["year_month", "app_name"])
        .agg(total_reviews=("score", "count"), negative_reviews=("score", lambda x: (x <= 2).sum()))
        .reset_index()
    )
    out["negative_percentage"] = out["negative_reviews"] / out["total_reviews"] * 100
    out["year_month"] = out["year_month"].astype(str)
    return out


def compute_version_analysis(df: pd.DataFrame, min_reviews: int = 30) -> pd.DataFrame:
    """Rating and negative share per app and app version, for versions with enough reviews."""
    out = (
        df.dropna(subset=["appVersion"])
        .groupby(["app_name", "appVersion"])
        .agg(
            review_count=("score", "count"),
            average_rating=("score", "mean"),
            negative_reviews=("score", lambda x: (x <= 2).sum()),
        )
        .reset_index()
    )
    out["negative_percentage"] = out["negative_reviews"] / out["review_count"] * 100
    out = out[out["review_count"] >= min_reviews]
    return out.sort_values(["app_name", "average_rating"], ascending=[True, False])


def compute_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly reviews, mean rating and satisfaction counts and percentages per app."""
    out = (
        df.groupby(["year_month", "app_name"])
        .agg(
            total_reviews=("score", "count"),
            average_rating=("score", "mean"),
            negative_reviews=("satisfaction", lambda x: (x == "Negative").sum()),
            neutral_reviews=("satisfaction", lambda x: (x == "Neutral").sum()),
            positive_reviews=("satisfaction", lambda x: (x == "Positive").sum()),
        )
        .reset_index()
    )
    out["year_month"] = out["year_month"].astype(str)
    for name in ("negative", "neutral", "positive"):
        out[f"{name}_percentage"] = out[f"{name}_reviews"] / out["total_reviews"] * 100
    out["average_rating"] = out["average_rating"].round(2)
    percentages = [f"{name}_percentage" for name in ("negative", "neutral", "positive")]
    out[percentages] = out[percentages].round(2)
    return out


# --------------------------------------------------------------------------- #
# EDA 2: issue categories
# --------------------------------------------------------------------------- #
def compute_category_frequency(df_q2: pd.DataFrame) -> pd.DataFrame:
    """Review count and percentage of each primary category."""
    counts = df_q2["primary_category"].value_counts()
    return pd.DataFrame({
        "Review Count": counts,
        "Percentage (%)": (counts / len(df_q2) * 100).round(2),
    })


def compute_complaint_summary(df_q2: pd.DataFrame) -> pd.DataFrame:
    """Frequency of each complaint category (reported problems only)."""
    complaints = df_q2[df_q2["experience_group"] == "Reported Problem"]
    counts = complaints["primary_category"].value_counts()
    return pd.DataFrame({
        "Complaint Count": counts,
        "% of All Complaints": (counts / len(complaints) * 100).round(2),
        "% of All 1,200 Reviews": (counts / len(df_q2) * 100).round(2),
    })


def compute_experience_by_app(df_q2: pd.DataFrame) -> dict:
    """Positive experiences against reported problems per app, with a chi-square test.

    Unclear reviews are left out. Returns ``counts``, ``percentages`` (within each app),
    ``chi2``, ``p_value``, ``dof`` and ``min_expected``.
    """
    subset = df_q2[df_q2["experience_group"].isin(["Positive Experience", "Reported Problem"])]
    counts = pd.crosstab(subset["experience_group"], subset["app_name"])
    percentages = pd.crosstab(subset["experience_group"], subset["app_name"], normalize="columns") * 100
    chi2, p_value, dof, expected = chi2_contingency(counts)
    return {
        "counts": counts,
        "percentages": percentages,
        "chi2": chi2,
        "p_value": p_value,
        "dof": dof,
        "min_expected": expected.min(),
    }


def compute_category_by_app_percentages(df_q2: pd.DataFrame) -> pd.DataFrame:
    """Percentage of each app's reviews in each primary category (categories as rows)."""
    return pd.crosstab(df_q2["primary_category"], df_q2["app_name"], normalize="columns") * 100


def build_category_by_app_summary(df_q2: pd.DataFrame) -> pd.DataFrame:
    """Long table of review counts and percentage of each app's reviews, for Tableau."""
    out = (
        df_q2.groupby(["app_name", "primary_category", "experience_group"])
        .size()
        .reset_index(name="review_count")
    )
    totals = out.groupby("app_name")["review_count"].transform("sum")
    out["pct_of_app_reviews"] = (out["review_count"] / totals * 100).round(2)
    return out


# --------------------------------------------------------------------------- #
# EDA 3: ratings against categories
# --------------------------------------------------------------------------- #
def compute_category_ratings(df_q3: pd.DataFrame) -> pd.DataFrame:
    """Review count, mean and median rating per category, lowest mean first."""
    return (
        df_q3.groupby("primary_category")
        .agg(
            review_count=("score", "count"),
            average_rating=("score", "mean"),
            median_rating=("score", "median"),
        )
        .reset_index()
        .sort_values("average_rating")
    )


def compute_rating_distribution(df_q3: pd.DataFrame, category_ratings: pd.DataFrame) -> pd.DataFrame:
    """Percentage of 1 to 5 star ratings within each category, highest mean rating first."""
    out = pd.crosstab(df_q3["primary_category"], df_q3["score"], normalize="index") * 100
    out = out.reindex(columns=[1, 2, 3, 4, 5], fill_value=0)
    order = category_ratings.sort_values("average_rating", ascending=False)["primary_category"]
    return out.reindex(order)


def compute_negative_rating_summary(df_q3: pd.DataFrame) -> pd.DataFrame:
    """Share of 1-2 star ratings within each category, highest share first."""
    out = (
        df_q3.groupby("primary_category")
        .agg(
            review_count=("score", "count"),
            negative_reviews=("is_negative", "sum"),
            negative_rating_percentage=("is_negative", "mean"),
        )
        .reset_index()
        .sort_values("negative_rating_percentage", ascending=False)
    )
    out["negative_rating_percentage"] *= 100
    return out


def compute_experience_rating_summary(df_q3: pd.DataFrame) -> pd.DataFrame:
    """Review counts for each experience group by rating group."""
    out = df_q3.groupby(["experience_group", "rating_group"]).size().unstack(fill_value=0)
    return out.reindex(columns=SATISFACTION_ORDER, fill_value=0)


def find_rating_mismatches(df_q3: pd.DataFrame) -> dict:
    """Reviews whose written experience and star rating disagree.

    Returns ``positive_low`` (positive experience, 1-2 stars), ``problem_high`` (reported
    problem, 4-5 stars) and ``all`` (both together, in that order).
    """
    positive_low = df_q3[(df_q3["experience_group"] == "Positive Experience") & (df_q3["score"] <= 2)]
    problem_high = df_q3[(df_q3["experience_group"] == "Reported Problem") & (df_q3["score"] >= 4)]
    return {
        "positive_low": positive_low,
        "problem_high": problem_high,
        "all": pd.concat([positive_low, problem_high]),
    }


def build_category_rating_export(
    category_ratings: pd.DataFrame, negative_summary: pd.DataFrame, decimals: int | None = 2
) -> pd.DataFrame:
    """Mean, median and negative share per category in one table, for Tableau."""
    out = category_ratings.merge(
        negative_summary[["primary_category", "negative_reviews", "negative_rating_percentage"]],
        on="primary_category",
        how="left",
        validate="one_to_one",
    )
    if decimals is not None:
        columns = ["average_rating", "median_rating", "negative_rating_percentage"]
        out[columns] = out[columns].round(decimals)
    return out

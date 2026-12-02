"""Load and prepare the review data used by the EDA notebook and the Tableau export script.

Every function takes DataFrames in and returns new ones. Nothing here writes to disk.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import ANNOTATION_RECONCILED_XLSX, LABELLED_DIR, PROCESSED_CSV

MVP_SAMPLE_CSV = LABELLED_DIR / "mvp_data_annotated_sample_60.csv"
SATISFACTION_ORDER = ["Negative", "Neutral", "Positive"]
REQUIRED_REVIEW_COLUMNS = ["reviewId", "score", "at", "app_name"]
REQUIRED_ANNOTATION_COLUMNS = ["reviewId", "app_name", "score", "primary_category"]


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def load_processed_reviews(path=PROCESSED_CSV) -> pd.DataFrame:
    """Read the processed review corpus. The file is never modified."""
    return pd.read_csv(path)


def load_reconciled_annotations(path=ANNOTATION_RECONCILED_XLSX) -> pd.DataFrame:
    """Read the reconciled manual annotations (1,200 reviews). The file is never modified."""
    return pd.read_excel(path, engine="openpyxl")


def load_mvp_sample(path=MVP_SAMPLE_CSV) -> pd.DataFrame:
    """Read the 60-review MVP sample (comma-separated UTF-8, so emojis survive). Never modified."""
    return pd.read_csv(path, encoding="utf-8-sig")


def validate_inputs(df: pd.DataFrame, df_annot: pd.DataFrame) -> None:
    """Stop early if a needed column is missing or a review id repeats."""
    for column in REQUIRED_REVIEW_COLUMNS:
        if column not in df.columns:
            raise ValueError(f"Processed dataset is missing column: {column}")
    for column in REQUIRED_ANNOTATION_COLUMNS:
        if column not in df_annot.columns:
            raise ValueError(f"Annotation dataset is missing column: {column}")
    if df["reviewId"].duplicated().any():
        raise ValueError("Duplicate reviewId values found in processed dataset.")
    if df_annot["reviewId"].duplicated().any():
        raise ValueError("Duplicate reviewId values found in annotation dataset.")


# --------------------------------------------------------------------------- #
# EDA 1: dates and satisfaction
# --------------------------------------------------------------------------- #
def add_date_columns(df: pd.DataFrame, date_col: str = "at") -> pd.DataFrame:
    """Copy of ``df`` with the date parsed and ``year``, ``month`` and ``year_month`` added."""
    data = df.copy()
    data[date_col] = pd.to_datetime(data[date_col], errors="coerce")
    data["year"] = data[date_col].dt.year
    data["month"] = data[date_col].dt.month
    data["year_month"] = data[date_col].dt.to_period("M")
    return data


def categorize_rating(score) -> str:
    """Negative for 1-2 stars, Neutral for 3, Positive for 4-5."""
    if score <= 2:
        return "Negative"
    if score == 3:
        return "Neutral"
    return "Positive"


def add_satisfaction(df: pd.DataFrame, score_col: str = "score") -> pd.DataFrame:
    """Copy of ``df`` with a ``satisfaction`` column (Unknown if the score is not 1 to 5)."""
    data = df.copy()
    data["satisfaction"] = np.select(
        [data[score_col].between(1, 2), data[score_col].eq(3), data[score_col].between(4, 5)],
        SATISFACTION_ORDER,
        default="Unknown",
    )
    return data


def prepare_review_data(df: pd.DataFrame) -> pd.DataFrame:
    """Dates and satisfaction in one step: the row-level table for EDA 1."""
    return add_satisfaction(add_date_columns(df))


# --------------------------------------------------------------------------- #
# EDA 2: annotated reviews
# --------------------------------------------------------------------------- #
def classify_experience(category: str) -> str:
    """Group a primary category into Positive Experience, Reported Problem or Other / Unclear."""
    if "POSITIVE" in category:
        return "Positive Experience"
    if "OTHER" in category or "UNCLEAR" in category or category in ("NAN", "NONE", ""):
        return "Other / Unclear"
    return "Reported Problem"


def prepare_annotated_reviews(df: pd.DataFrame, df_annot: pd.DataFrame) -> pd.DataFrame:
    """Annotations joined to review metadata, with names and categories standardised."""
    extra = [
        c for c in ["review_length", "at", "appVersion", "thumbsUpCount"]
        if c in df.columns and c not in df_annot.columns
    ]
    data = df_annot.merge(df[["reviewId"] + extra], on="reviewId", how="left", validate="one_to_one")

    data["app_name"] = data["app_name"].astype(str).str.strip().replace({"MCo-opCash Retail": "MCo-opCash"})
    data["primary_category"] = data["primary_category"].astype(str).str.strip().str.upper()
    if "secondary_category" in data.columns:
        data["secondary_category"] = (
            data["secondary_category"].fillna("NONE").astype(str).str.strip().str.upper()
        )
    data["experience_group"] = data["primary_category"].apply(classify_experience)
    return data


# --------------------------------------------------------------------------- #
# EDA 3: ratings against categories
# --------------------------------------------------------------------------- #
def prepare_rating_analysis(df_q2: pd.DataFrame) -> pd.DataFrame:
    """Annotated reviews with a valid 1-5 rating, plus ``rating_group`` and ``is_negative``."""
    data = df_q2.copy()
    data["score"] = pd.to_numeric(data["score"], errors="coerce")
    data = data.dropna(subset=["score", "primary_category"]).copy()
    data = data[data["score"].between(1, 5)].copy()
    if data.empty:
        raise ValueError("No valid customer ratings available for EDA 3.")
    data["rating_group"] = data["score"].apply(categorize_rating)
    data["is_negative"] = data["score"].le(2).astype(int)
    return data

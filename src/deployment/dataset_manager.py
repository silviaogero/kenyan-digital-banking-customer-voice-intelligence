
"""Shared dataset manager for Sauti Insights.

Manages historical and newly uploaded review datasets separately
without modifying the original historical deployment files.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.deployment.data import load_deployment_data


# ============================================================
# 1. DATASET CONFIGURATION
# ============================================================

DATASET_COLUMNS = [
    "review_id",
    "app_name",
    "review_text",
    "rating",
    "review_date",
    "category",
    "category_source",
    "confidence",
    "sentiment_rating",
    "sentiment_text",
    "sentiment_score",
]

REQUIRED_DATASET_COLUMNS = [
    "review_id",
    "app_name",
    "review_text",
]

HISTORICAL_MODE = "Historical Reviews"
UPLOADED_MODE = "New Uploaded Reviews"

DATASET_MODES = [
    HISTORICAL_MODE,
    UPLOADED_MODE,
]


# ============================================================
# 2. DATASET STANDARDISATION
# ============================================================

def standardise_dataset(data: pd.DataFrame) -> pd.DataFrame:
    """Validate and standardise a review dataset."""

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Dataset must be a pandas DataFrame.")

    missing = [
        column
        for column in REQUIRED_DATASET_COLUMNS
        if column not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Dataset is missing required columns: {missing}"
        )

    result = data.copy()

    # Add optional fields when they are missing.
    for column in DATASET_COLUMNS:
        if column not in result.columns:
            result[column] = pd.NA

    result = result[DATASET_COLUMNS].copy()

    # Standardise review IDs.
    result["review_id"] = (
        result["review_id"]
        .astype("string")
        .str.strip()
    )

    if (
        result["review_id"].isna().any()
        or (result["review_id"] == "").any()
    ):
        raise ValueError("Dataset contains missing review IDs.")

    # Standardise application names and review text.
    result["app_name"] = (
        result["app_name"]
        .astype("string")
        .str.strip()
    )

    result["review_text"] = (
        result["review_text"]
        .fillna("")
        .astype(str)
        .str.strip()
    )

    # Standardise numeric fields.
    for column in ["rating", "confidence", "sentiment_score"]:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        )

    # Standardise dates.
    result["review_date"] = pd.to_datetime(
        result["review_date"],
        errors="coerce",
        utc=True,
    ).dt.tz_localize(None)

    # Standardise categorical fields.
    for column in [
        "category",
        "category_source",
        "sentiment_rating",
        "sentiment_text",
    ]:
        result[column] = (
            result[column]
            .astype("string")
            .str.strip()
        )

    return result.reset_index(drop=True)


# ============================================================
# 3. HISTORICAL DATASET
# ============================================================

@st.cache_data(show_spinner="Loading historical reviews...")
def get_historical_dataset() -> pd.DataFrame:
    """Load the original historical deployment dataset."""

    historical = load_deployment_data()

    return standardise_dataset(historical)


# ============================================================
# 4. UPLOADED DATASET
# ============================================================

def get_uploaded_dataset() -> pd.DataFrame:
    """Retrieve uploaded reviews stored in the current session."""

    uploaded = st.session_state.get("uploaded_dataset")

    if uploaded is None:
        return pd.DataFrame(columns=DATASET_COLUMNS)

    return standardise_dataset(uploaded)


# ============================================================
# 5. PUBLISH PROCESSED REVIEWS
# ============================================================

def add_uploaded_reviews(reviews: pd.DataFrame) -> dict:
    """Publish processed reviews into the uploaded dataset.

    Existing historical and uploaded review IDs are not added again.
    Duplicate IDs within the incoming batch are also removed.
    """

    new_reviews = standardise_dataset(reviews)

    existing_reviews = get_uploaded_dataset()
    historical_reviews = get_historical_dataset()

    # Collect IDs already present in either dataset.
    existing_ids = (
        set(existing_reviews["review_id"].astype(str))
        | set(historical_reviews["review_id"].astype(str))
    )

    # Remove duplicate IDs within the incoming batch.
    unique_batch = new_reviews.drop_duplicates(
        subset=["review_id"],
        keep="first",
    )

    duplicate_count = len(new_reviews) - len(unique_batch)

    # Exclude IDs already present in historical or uploaded data.
    duplicate_mask = unique_batch["review_id"].astype(str).isin(
        existing_ids
    )

    duplicate_count += int(duplicate_mask.sum())

    new_unique = unique_batch.loc[~duplicate_mask].copy()

    # Append only genuinely new reviews.
    updated = pd.concat(
        [existing_reviews, new_unique],
        ignore_index=True,
    )

    st.session_state["uploaded_dataset"] = updated

    # Automatically select the uploaded dataset after publishing.
    if not updated.empty:
        set_dataset_mode(UPLOADED_MODE)

    return {
        "added": len(new_unique),
        "duplicates_skipped": duplicate_count,
        "total_uploaded": len(updated),
    }


# ============================================================
# 6. ACTIVE DATASET
# ============================================================

def get_active_dataset() -> pd.DataFrame:
    """Return the dataset currently selected for analysis."""

    selected_mode = st.session_state.get(
        "dataset_mode",
        HISTORICAL_MODE,
    )

    if selected_mode == UPLOADED_MODE:
        return get_uploaded_dataset()

    return get_historical_dataset().copy()


# ============================================================
# 7. DATASET MODE MANAGEMENT
# ============================================================

def set_dataset_mode(mode: str) -> None:
    """Set the dataset mode used by all dashboards."""

    if mode not in DATASET_MODES:
        raise ValueError(
            f"Invalid dataset mode. Choose from: {DATASET_MODES}"
        )

    st.session_state["dataset_mode"] = mode


# ============================================================
# 8. DATASET SUMMARY
# ============================================================

def get_dataset_summary() -> dict:
    """Return record counts for both available datasets."""

    historical = get_historical_dataset()
    uploaded = get_uploaded_dataset()

    return {
        "historical": len(historical),
        "uploaded": len(uploaded),
    }


# ============================================================
# 9. SHARED DATASET SELECTOR
# ============================================================

def render_dataset_selector() -> None:
    """Render the shared dataset selector in the sidebar."""

    st.session_state.setdefault(
        "dataset_mode",
        HISTORICAL_MODE,
    )

    st.sidebar.selectbox(
        "Dataset for Analysis",
        options=DATASET_MODES,
        key="dataset_mode",
        help=(
            "Historical Reviews analyses the original historical "
            "dataset. New Uploaded Reviews analyses only the "
            "processed reviews published through CSV Upload."
        ),
    )



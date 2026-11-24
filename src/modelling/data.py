
"""Load and validate labelled datasets for baseline modelling experiments."""

import pandas as pd

from src.config import (
    ANNOTATION_XLSX,
    ANNOTATION_RECONCILED_XLSX,
    PROCESSED_CSV,
    CATEGORIES,
    RECONCILED_CATEGORIES,
)


def _check_file(path):
    """Raise an error if a required input file is missing."""
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {path}")


def validate_dataset(data, dataset_name, allowed_categories):
    """Validate data before it enters a modelling experiment."""

    required = ["reviewId", "content", "primary_category"]

    missing_columns = set(required) - set(data.columns)
    if missing_columns:
        raise ValueError(
            f"{dataset_name} is missing columns: {sorted(missing_columns)}"
        )

    if data["reviewId"].isna().any():
        raise ValueError(f"{dataset_name} contains missing review IDs.")

    if data["reviewId"].duplicated().any():
        raise ValueError(f"{dataset_name} contains duplicate review IDs.")

    if data["content"].isna().any():
        raise ValueError(f"{dataset_name} contains missing review text.")

    if data["content"].astype(str).str.strip().eq("").any():
        raise ValueError(f"{dataset_name} contains empty review text.")

    if data["primary_category"].isna().any():
        raise ValueError(f"{dataset_name} contains missing labels.")

    unexpected = (
        set(data["primary_category"].unique()) - set(allowed_categories)
    )
    if unexpected:
        raise ValueError(
            f"{dataset_name} contains unapproved categories: {unexpected}"
        )

    print(f"\n{dataset_name} validated successfully.")
    print(f"Reviews: {len(data)}")
    print(f"Categories: {data['primary_category'].nunique()}")

    return data.reset_index(drop=True)


def load_initial_dataset():
    """Load original annotations for the initial experiment."""

    _check_file(ANNOTATION_XLSX)

    data = pd.read_excel(ANNOTATION_XLSX)
    data = data[["reviewId", "content", "primary_category"]].copy()

    return validate_dataset(data, "Initial dataset", CATEGORIES)


def load_updated_dataset():
    """Join reconciled labels to processed emoji-preserving review text."""

    _check_file(ANNOTATION_RECONCILED_XLSX)
    _check_file(PROCESSED_CSV)

    annotations = pd.read_excel(ANNOTATION_RECONCILED_XLSX)
    processed = pd.read_csv(PROCESSED_CSV)

    annotations = annotations[["reviewId", "primary_category"]].copy()
    processed = processed[["reviewId", "content_emoji_text"]].copy()

    data = annotations.merge(
        processed,
        on="reviewId",
        how="left",
        validate="one_to_one",
        indicator=True,
    )

    unmatched = data[data["_merge"] == "left_only"]
    expected_missing_id = "e9e386f8-81c0-45d7-889b-5f67f9897768"

    if set(unmatched["reviewId"]) != {expected_missing_id}:
        raise ValueError(
            "Unexpected unmatched reviews found. Investigate before modelling:\n"
            f"{unmatched[['reviewId', 'primary_category']]}"
        )

    print("\nDocumented data exclusion:")
    print(f"Review ID: {expected_missing_id}")
    print("Reason: Absent from both raw and processed datasets.")
    print("Excluded from the updated experiment.")

    data = data[data["_merge"] == "both"].copy()
    data = data.drop(columns="_merge")
    data = data.rename(columns={"content_emoji_text": "content"})

    return validate_dataset(
        data,
        "Updated dataset",
        RECONCILED_CATEGORIES,
    )

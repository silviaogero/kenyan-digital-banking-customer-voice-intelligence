"""Load and validate the reconciled dataset for baseline modelling."""

import pandas as pd

from src.config import (
    ANNOTATION_RECONCILED_XLSX,
    CATEGORIES,
    RECONCILED_CATEGORIES,
)


def _check_file(path):
    """Raise an error if the required input file is missing."""
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {path}")


def validate_dataset(data, allowed_categories=RECONCILED_CATEGORIES):
    """Validate the reconciled dataset before modelling."""

    required = [
        "reviewId",
        "app_name",
        "content",
        "primary_category",
    ]

    missing_columns = set(required) - set(data.columns)
    if missing_columns:
        raise ValueError(
            f"Reconciled dataset is missing columns: {sorted(missing_columns)}"
        )

    if data["reviewId"].isna().any():
        raise ValueError("Reconciled dataset contains missing review IDs.")

    if data["reviewId"].duplicated().any():
        raise ValueError("Reconciled dataset contains duplicate review IDs.")

    if data["app_name"].isna().any():
        raise ValueError("Reconciled dataset contains missing application names.")

    if data["content"].isna().any():
        raise ValueError("Reconciled dataset contains missing review text.")

    if data["content"].astype(str).str.strip().eq("").any():
        raise ValueError("Reconciled dataset contains empty review text.")

    if data["primary_category"].isna().any():
        raise ValueError("Reconciled dataset contains missing labels.")

    unexpected = (
        set(data["primary_category"].unique()) - set(allowed_categories)
    )
    if unexpected:
        raise ValueError(
            f"Reconciled dataset contains unapproved categories: {unexpected}"
        )

    print("\nReconciled dataset validated successfully.")
    print(f"Reviews: {len(data)}")
    print(f"Applications: {data['app_name'].nunique()}")
    print(f"Categories: {data['primary_category'].nunique()}")

    return data.reset_index(drop=True)


def load_reconciled_dataset():
    """Load the reconciled annotations as the single modelling dataset."""

    _check_file(ANNOTATION_RECONCILED_XLSX)

    data = pd.read_excel(ANNOTATION_RECONCILED_XLSX)

    data = data[
        ["reviewId", "app_name", "content", "primary_category"]
    ].copy()

    return validate_dataset(data)


def load_modelling_dataset():
    """Return (development, test) for modelling, with expansion labels added.

    - The reconciled 1,200 workbook is read but never modified (EDA source).
    - The test set is exactly the reconciled test split from ``split_dataset``,
      so it stays a random sample and remains comparable with earlier baselines.
    - Expansion labels (targeted annotation rounds) are added to development
      only. Any expansion review whose text matches a test review is dropped.
    - A ``label_source`` column records where each row came from.
    """
    from src.modelling.expansion import load_expansion_labels
    from src.modelling.splits import normalise_review_text, split_dataset

    reconciled = load_reconciled_dataset()
    reconciled["label_source"] = "reconciled_1200"
    development, test = split_dataset(reconciled)

    columns = ["reviewId", "app_name", "content", "primary_category"]
    expansion = load_expansion_labels()
    if not expansion.empty:
        expansion = expansion[columns + ["annotation_round"]].copy()
        expansion["label_source"] = (
            "expansion_round_" + expansion["annotation_round"].astype(int).astype(str)
        )
        expansion = expansion.drop(columns="annotation_round")

        test_text = set(normalise_review_text(test))
        expansion = expansion[~normalise_review_text(expansion).isin(test_text)]
        expansion = validate_dataset(expansion, allowed_categories=CATEGORIES)

        development = pd.concat([development, expansion], ignore_index=True)

    if development["reviewId"].duplicated().any():
        raise ValueError("Duplicate review IDs across reconciled and expansion data.")

    print("\nModelling dataset:")
    print(development["label_source"].value_counts().to_string())
    print(f"Test (reconciled only, untouched): {len(test)}")

    return development.reset_index(drop=True), test.reset_index(drop=True)

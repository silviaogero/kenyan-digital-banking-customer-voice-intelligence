"""
Tableau Data Export Script

Regenerates Tableau-ready CSV datasets for EDA Questions 1, 2 and 3.

Run from the project root:
    python scripts/export_tableau.py
"""

from pathlib import Path
import sys

import pandas as pd
import numpy as np


# ============================================================
# 1. PROJECT PATH CONFIGURATION
# ============================================================

# Resolve the project root from this script's location.
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

PROCESSED_DIR = DATA_DIR / "processed"
LABELLED_DIR = DATA_DIR / "labelled"

# Input datasets
PROCESSED_CSV = (
    PROCESSED_DIR / "kenyan_banking_reviews_processed.csv"
)

ANNOTATION_XLSX = (
    LABELLED_DIR / "kenyan_banking_reviews_annotation_reconciled.xlsx"
)


# ============================================================
# 2. INPUT VALIDATION AND LOADING
# ============================================================

def load_input_data():
    """
    Load the processed reviews and reconciled annotations.

    Original input datasets are only read and never modified.
    """

    print("\nLoading project input datasets...")

    # Check that the required input files exist.
    required_files = [
        PROCESSED_CSV,
        ANNOTATION_XLSX
    ]

    for file_path in required_files:

        if not file_path.exists():
            raise FileNotFoundError(
                f"Required input file not found: {file_path}\n"
                "Please confirm that the dataset exists in "
                "the expected project directory."
            )

    # Load processed customer reviews.
    df = pd.read_csv(PROCESSED_CSV)

    # Load reconciled manual annotations.
    df_annot = pd.read_excel(
        ANNOTATION_XLSX,
        engine="openpyxl"
    )

    # Validate essential input columns.
    required_review_columns = [
        "reviewId",
        "score",
        "at",
        "app_name"
    ]

    required_annotation_columns = [
        "reviewId",
        "app_name",
        "score",
        "primary_category"
    ]

    for column in required_review_columns:

        if column not in df.columns:
            raise ValueError(
                f"Processed dataset is missing column: {column}"
            )

    for column in required_annotation_columns:

        if column not in df_annot.columns:
            raise ValueError(
                f"Annotation dataset is missing column: {column}"
            )

    # Prevent ambiguous one-to-one annotation merging.
    if df["reviewId"].duplicated().any():
        raise ValueError(
            "Duplicate reviewId values found in processed dataset."
        )

    if df_annot["reviewId"].duplicated().any():
        raise ValueError(
            "Duplicate reviewId values found in annotation dataset."
        )

    print(f"Processed reviews loaded: {len(df):,}")
    print(f"Reconciled annotations loaded: {len(df_annot):,}")

    return df, df_annot
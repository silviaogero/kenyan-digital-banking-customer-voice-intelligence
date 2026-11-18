"""
Restores corrupted Unicode characters in the annotated banking reviews dataset by matching review IDs against the original CSV
dataset containing intact review text.

Methodology:
    1. Load the annotated Excel workbook.
    2. Load the original CSV dataset.
    3. Validate review IDs in both datasets.
    4. Match records using the unique reviewId column.
    5. Restore the original review text while preserving annotations.
    6. Validate the repaired dataset.
    7. Export the repaired dataset to a new Excel workbook.

"""

from pathlib import Path
import pandas as pd


# 1. File Paths and Constants

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ANNOTATED_FILE = (
    PROJECT_ROOT
    / "data"
    / "labelled"
    / "kenyan_banking_reviews_annotation.xlsx"
)

SOURCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "labelled"
    / "kenyan_banking_reviews_annotation_sample_1200.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "labelled"
    / "kenyan_banking_reviews_annotation_repaired.xlsx"
)

print("Project root:", PROJECT_ROOT)
print("CSV path:", SOURCE_FILE)
print("CSV exists:", SOURCE_FILE.exists())

ID_COLUMN = "reviewId"
TEXT_COLUMN = "content"
REPLACEMENT_CHARACTER = "\uFFFD"


# 2. Loading Datasets

def load_datasets():
    """Load the annotated workbook and original CSV dataset."""

    print("\nLoading datasets...")

    if not ANNOTATED_FILE.exists():
        raise FileNotFoundError(
            f"Annotated workbook not found: {ANNOTATED_FILE}"
        )

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(
            f"Original CSV file not found: {SOURCE_FILE}"
        )

    annotated_df = pd.read_excel(ANNOTATED_FILE)
    source_df = pd.read_csv(SOURCE_FILE)

    print(f"Annotated dataset: {annotated_df.shape}")
    print(f"Original dataset: {source_df.shape}")

    return annotated_df, source_df


# 3.validating Datasets

def validate_datasets(annotated_df, source_df):
    """Validate required columns and review IDs."""

    required_columns = {ID_COLUMN, TEXT_COLUMN}

    for name, df in [
        ("Annotated workbook", annotated_df),
        ("Original CSV", source_df)
    ]:
        missing_columns = required_columns - set(df.columns)

        if missing_columns:
            raise ValueError(
                f"{name} is missing columns: {missing_columns}"
            )

        if df[ID_COLUMN].isna().any():
            raise ValueError(f"{name} contains missing review IDs.")

        if df[ID_COLUMN].duplicated().any():
            raise ValueError(f"{name} contains duplicate review IDs.")

    annotated_ids = set(annotated_df[ID_COLUMN])
    source_ids = set(source_df[ID_COLUMN])

    if annotated_ids != source_ids:
        raise ValueError(
            "Review IDs do not match between the two datasets. "
            f"Missing from source: {len(annotated_ids - source_ids)}. "
            f"Missing from annotations: {len(source_ids - annotated_ids)}."
        )

    print("Dataset validation successful.")


# 4. Repairing Unicode Corruption

def repair_unicode(annotated_df, source_df):
    """
    Restore original review text using reviewId.

    All annotation columns are retained from the Excel workbook.
    """

    repaired_df = annotated_df.copy()

    original_text = source_df.set_index(ID_COLUMN)[TEXT_COLUMN]

    repaired_df[TEXT_COLUMN] = (
        repaired_df[ID_COLUMN].map(original_text)
    )

    if repaired_df[TEXT_COLUMN].isna().any():
        raise ValueError(
            "Some review texts could not be restored."
        )

    print("Original review text successfully restored.")

    return repaired_df


# 5. Validating Repaired Dataset

def validate_repair(annotated_df, repaired_df):
    """Check the integrity of the repaired dataset."""

    corrupted_before = (
        annotated_df[TEXT_COLUMN]
        .str.contains(REPLACEMENT_CHARACTER, na=False)
        .sum()
    )

    corrupted_after = (
        repaired_df[TEXT_COLUMN]
        .str.contains(REPLACEMENT_CHARACTER, na=False)
        .sum()
    )

    missing_text = repaired_df[TEXT_COLUMN].isna().sum()

    print("\nREPAIR VALIDATION")
    print("-" * 45)
    print(f"Original corrupted reviews: {corrupted_before}")
    print(f"Remaining corrupted reviews: {corrupted_after}")
    print(f"Missing review texts: {missing_text}")

    if corrupted_after > 0 or missing_text > 0:
        raise ValueError("Unicode repair validation failed.")

    # Verify annotation columns remain unchanged.
    annotation_columns = [
        col for col in annotated_df.columns
        if col not in [TEXT_COLUMN]
    ]

    pd.testing.assert_frame_equal(
        annotated_df[annotation_columns].reset_index(drop=True),
        repaired_df[annotation_columns].reset_index(drop=True)
    )

    print("Annotation integrity verified.")
    print("Unicode repair validation successful.")


# 6. Exporting Repaired Dataset

def save_repaired_dataset(repaired_df):
    """Save the repaired dataset without overwriting the original."""

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    repaired_df.to_excel(
        OUTPUT_FILE,
        index=False,
        engine="openpyxl"
    )

    print(f"\nRepaired dataset saved to:\n{OUTPUT_FILE}")


# Main Execution Workflow

def main():
    """Execute the Unicode repair workflow."""

    print("=" * 55)
    print("UNICODE CORRUPTION DETECTION AND REPAIR")
    print("Kenyan Digital Banking Customer Voice Intelligence")
    print("=" * 55)

    annotated_df, source_df = load_datasets()

    validate_datasets(annotated_df, source_df)

    repaired_df = repair_unicode(
        annotated_df,
        source_df
    )

    validate_repair(
        annotated_df,
        repaired_df
    )

    save_repaired_dataset(repaired_df)

    print("\nProcess completed successfully!")


if __name__ == "__main__":
    main()

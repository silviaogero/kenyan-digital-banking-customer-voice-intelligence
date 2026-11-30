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

# 1. PROJECT PATH CONFIGURATION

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


# 2. INPUT VALIDATION AND LOADING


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


# 3. EDA QUESTION 1 EXPORTS
# Customer Complaints and Satisfaction Over Time


def export_eda_q1(df):
    """
    Prepare and generate the two Tableau datasets for EDA Q1.

    Reuses the existing notebook logic for:
    - Row-level customer review preparation.
    - Monthly review and satisfaction aggregation.
    """

    print("\n[1/3] Preparing EDA Question 1 exports...")

    # Work on a copy to protect the original input DataFrame.
    df_q1 = df.copy()

    # Convert review dates to datetime.
    df_q1["at"] = pd.to_datetime(
        df_q1["at"],
        errors="coerce"
    )

    # Extract temporal features.
    df_q1["year"] = df_q1["at"].dt.year
    df_q1["month"] = df_q1["at"].dt.month

    df_q1["year_month"] = (
        df_q1["at"].dt.to_period("M")
    )

    # Classify customer satisfaction using the existing
    # rating thresholds from the EDA notebook.
    df_q1["satisfaction"] = np.select(
        [
            df_q1["score"].between(1, 2),
            df_q1["score"].eq(3),
            df_q1["score"].between(4, 5)
        ],
        [
            "Negative",
            "Neutral",
            "Positive"
        ],
        default="Unknown"
    )

    # Calculate monthly customer review and satisfaction metrics.
    monthly_trends = (
        df_q1.groupby(["year_month", "app_name"])
        .agg(
            total_reviews=("score", "count"),

            average_rating=("score", "mean"),

            negative_reviews=(
                "satisfaction",
                lambda x: (x == "Negative").sum()
            ),

            neutral_reviews=(
                "satisfaction",
                lambda x: (x == "Neutral").sum()
            ),

            positive_reviews=(
                "satisfaction",
                lambda x: (x == "Positive").sum()
            )
        )
        .reset_index()
    )

    # Convert monthly periods into strings for Tableau.
    monthly_trends["year_month"] = (
        monthly_trends["year_month"].astype(str)
    )

    # Calculate monthly satisfaction percentages.
    for category in ["negative", "neutral", "positive"]:

        monthly_trends[f"{category}_percentage"] = (
            monthly_trends[f"{category}_reviews"]
            / monthly_trends["total_reviews"] * 100
        )

    # Round numerical measures consistently with the notebook.
    monthly_trends["average_rating"] = (
        monthly_trends["average_rating"].round(2)
    )

    percentage_columns = [
        "negative_percentage",
        "neutral_percentage",
        "positive_percentage"
    ]

    monthly_trends[percentage_columns] = (
        monthly_trends[percentage_columns].round(2)
    )

    # Return both Tableau datasets.
    exports = {
        "eda_q1_cleaned_reviews.csv": df_q1,
        "eda_q1_monthly_trends.csv": monthly_trends
    }

    for filename, dataset in exports.items():

        print(
            f"Prepared {filename}: "
            f"{dataset.shape[0]:,} rows, "
            f"{dataset.shape[1]} columns"
        )

    return exports


# 4. EDA QUESTION 2 EXPORTS
# Customer Complaints by Category and Application

def export_eda_q2(df, df_annot):
    """
    Prepare and export Tableau datasets for EDA Question 2.

    Reuses the annotation enrichment, category standardization
    and experience grouping logic from the EDA notebook.
    """

    print("\n[2/3] Preparing EDA Question 2 exports...")

    # Identify additional metadata columns from processed data.
    cols_to_add = [
        c for c in [
            "review_length",
            "at",
            "appVersion",
            "thumbsUpCount"
        ]
        if c in df.columns and c not in df_annot.columns
    ]

    # Merge annotations with processed review metadata.
    df_q2 = df_annot.merge(
        df[["reviewId"] + cols_to_add],
        on="reviewId",
        how="left",
        validate="one_to_one"
    )

    # Standardize application names.
    df_q2["app_name"] = (
        df_q2["app_name"]
        .astype(str)
        .str.strip()
        .replace({
            "MCo-opCash Retail": "MCo-opCash"
        })
    )

    # Standardize primary issue categories.
    df_q2["primary_category"] = (
        df_q2["primary_category"]
        .astype(str)
        .str.strip()
        .str.upper()
    )

    # Standardize secondary categories when available.
    if "secondary_category" in df_q2.columns:

        df_q2["secondary_category"] = (
            df_q2["secondary_category"]
            .fillna("NONE")
            .astype(str)
            .str.strip()
            .str.upper()
        )

    # Classify customer experiences into broader groups.
    def classify_experience(category):

        if "POSITIVE" in category:
            return "Positive Experience"

        elif (
            "OTHER" in category
            or "UNCLEAR" in category
            or category in ("NAN", "NONE", "")
        ):
            return "Other / Unclear"

        else:
            return "Reported Problem"

    df_q2["experience_group"] = (
        df_q2["primary_category"].apply(
            classify_experience
        )
    )

    # Generate the application and category summary.
    summary_tbl = (
        df_q2.groupby(
            [
                "app_name",
                "primary_category",
                "experience_group"
            ]
        )
        .size()
        .reset_index(name="review_count")
    )

    # Calculate category percentages within each application.
    app_totals = (
        summary_tbl.groupby("app_name")["review_count"]
        .transform("sum")
    )

    summary_tbl["pct_of_app_reviews"] = (
        summary_tbl["review_count"]
        / app_totals * 100
    ).round(2)

    # Return the two Q2 Tableau datasets.
    exports = {
        "eda_q2_cleaned_annotations.csv": df_q2,
        "eda_q2_category_by_app_summary.csv": summary_tbl
    }

    for filename, dataset in exports.items():

        print(
            f"Prepared {filename}: "
            f"{dataset.shape[0]:,} rows, "
            f"{dataset.shape[1]} columns"
        )

    return exports


# 5. EDA QUESTION 3 EXPORTS
# Customer Ratings and Review Relationships

def export_eda_q3(df_q2):
    """
    Prepare and export Tableau datasets for EDA Question 3.

    Reuses the rating preparation, category aggregation
    and negative rating calculations from the EDA notebook.
    """

    print("\n[3/3] Preparing EDA Question 3 exports...")

    # Create a separate copy of the Q2 annotated dataset.
    df_q3 = df_q2.copy()

    # Convert customer ratings to numeric values.
    df_q3["score"] = pd.to_numeric(
        df_q3["score"],
        errors="coerce"
    )

    # Remove missing ratings and primary categories.
    df_q3 = df_q3.dropna(
        subset=["score", "primary_category"]
    ).copy()

    # Retain valid ratings between 1 and 5.
    df_q3 = df_q3[
        df_q3["score"].between(1, 5)
    ].copy()

    if df_q3.empty:
        raise ValueError(
            "No valid customer ratings available for EDA Q3."
        )

    # Classify ratings into satisfaction groups.
    def categorize_rating(score):

        if score <= 2:
            return "Negative"

        elif score == 3:
            return "Neutral"

        else:
            return "Positive"

    df_q3["rating_group"] = (
        df_q3["score"].apply(categorize_rating)
    )

    # Calculate average and median ratings per category.
    category_ratings = (
        df_q3.groupby("primary_category")
        .agg(
            review_count=("score", "count"),
            average_rating=("score", "mean"),
            median_rating=("score", "median")
        )
        .reset_index()
        .sort_values("average_rating")
    )

    # Identify negative customer ratings (1–2 stars).
    df_q3["is_negative"] = (
        df_q3["score"].le(2).astype(int)
    )

    # Calculate negative rating statistics per category.
    negative_rating_summary = (
        df_q3.groupby("primary_category")
        .agg(
            review_count=("score", "count"),
            negative_reviews=("is_negative", "sum"),
            negative_rating_percentage=(
                "is_negative", "mean"
            )
        )
        .reset_index()
        .sort_values(
            "negative_rating_percentage",
            ascending=False
        )
    )

    # Convert negative rating proportions to percentages.
    negative_rating_summary[
        "negative_rating_percentage"
    ] *= 100

    # Combine average ratings and negative rating summaries.
    category_rating_export = category_ratings.merge(
        negative_rating_summary[
            [
                "primary_category",
                "negative_reviews",
                "negative_rating_percentage"
            ]
        ],
        on="primary_category",
        how="left",
        validate="one_to_one"
    )

    # Round summary measures for consistency.
    category_rating_export[
        [
            "average_rating",
            "median_rating",
            "negative_rating_percentage"
        ]
    ] = category_rating_export[
        [
            "average_rating",
            "median_rating",
            "negative_rating_percentage"
        ]
    ].round(2)

    # Return the two Q3 Tableau datasets.
    exports = {
        "eda_q3_cleaned_ratings.csv": df_q3,
        "eda_q3_category_rating_summary.csv": (
            category_rating_export
        )
    }

    for filename, dataset in exports.items():

        print(
            f"Prepared {filename}: "
            f"{dataset.shape[0]:,} rows, "
            f"{dataset.shape[1]} columns"
        )

    return exports

# 6. EXPECTED TABLEAU EXPORT SCHEMAS

EXPECTED_SCHEMAS = {

    "eda_q1_cleaned_reviews.csv": [
        "reviewId", "content", "content_emoji_text",
        "score", "thumbsUpCount", "at", "replyContent",
        "repliedAt", "appVersion", "app_name",
        "review_length", "year", "month",
        "year_month", "satisfaction"
    ],

    "eda_q1_monthly_trends.csv": [
        "year_month", "app_name", "total_reviews",
        "average_rating", "negative_reviews",
        "neutral_reviews", "positive_reviews",
        "negative_percentage", "neutral_percentage",
        "positive_percentage"
    ],

    "eda_q2_cleaned_annotations.csv": [
        "reviewId", "app_name", "at", "score", "content",
        "primary_category", "secondary_category",
        "review_length", "appVersion",
        "thumbsUpCount", "experience_group"
    ],

    "eda_q2_category_by_app_summary.csv": [
        "app_name", "primary_category",
        "experience_group", "review_count",
        "pct_of_app_reviews"
    ],

    "eda_q3_cleaned_ratings.csv": [
        "reviewId", "app_name", "at", "score", "content",
        "primary_category", "secondary_category",
        "review_length", "appVersion",
        "thumbsUpCount", "experience_group",
        "rating_group", "is_negative"
    ],

    "eda_q3_category_rating_summary.csv": [
        "primary_category", "review_count",
        "average_rating", "median_rating",
        "negative_reviews", "negative_rating_percentage"
    ]
}


# 7. VALIDATE GENERATED DATASETS

def validate_exports(exports):
    """
    Validate the generated Tableau datasets before export.

    Checks expected filenames, schemas, empty datasets
    and numerical data types.
    """

    print("\nValidating Tableau export datasets...")

    # Confirm all six expected datasets are available.
    if set(exports.keys()) != set(EXPECTED_SCHEMAS.keys()):
        raise ValueError(
            "The generated Tableau datasets do not "
            "match the six expected export files."
        )

    # Define numerical columns for validation.
    numeric_columns = {
        "eda_q1_monthly_trends.csv": [
            "total_reviews",
            "average_rating",
            "negative_reviews",
            "neutral_reviews",
            "positive_reviews",
            "negative_percentage",
            "neutral_percentage",
            "positive_percentage"
        ],

        "eda_q2_category_by_app_summary.csv": [
            "review_count",
            "pct_of_app_reviews"
        ],

        "eda_q3_cleaned_ratings.csv": [
            "score",
            "is_negative"
        ],

        "eda_q3_category_rating_summary.csv": [
            "review_count",
            "average_rating",
            "median_rating",
            "negative_reviews",
            "negative_rating_percentage"
        ]
    }

    # Validate each dataset.
    for filename, dataset in exports.items():

        # Check that the dataset contains records.
        if dataset.empty:
            raise ValueError(
                f"Export dataset is empty: {filename}"
            )

        # Check exact column names and ordering.
        expected_columns = EXPECTED_SCHEMAS[filename]

        if dataset.columns.tolist() != expected_columns:
            raise ValueError(
                f"Schema mismatch in {filename}.\n"
                f"Expected: {expected_columns}\n"
                f"Received: {dataset.columns.tolist()}"
            )

        # Check numerical columns.
        for column in numeric_columns.get(filename, []):

            if not pd.api.types.is_numeric_dtype(
                dataset[column]
            ):
                raise TypeError(
                    f"Column '{column}' in {filename} "
                    "must contain numeric values."
                )

        print(
            f"VALIDATED: {filename} "
            f"({dataset.shape[0]:,} rows, "
            f"{dataset.shape[1]} columns)"
        )

    print("All six Tableau datasets passed validation.")


# ============================================================
# 8. EXPORT VALIDATED DATASETS
# ============================================================

def save_exports(exports):
    """
    Save validated Tableau datasets to data/processed/.
    """

    # Create output directory if it does not exist.
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("\nExporting Tableau CSV files...")

    # Save each dataset without its DataFrame index.
    for filename, dataset in exports.items():

        output_path = PROCESSED_DIR / filename

        dataset.to_csv(
            output_path,
            index=False,
            encoding="utf-8"
        )

        print(
            f"EXPORTED: {filename} "
            f"({dataset.shape[0]:,} rows)"
        )

    print(
        f"\nExport location: {PROCESSED_DIR}"
    )


# 9. MAIN COMMAND-LINE EXECUTION

def main():
    """
    Execute all Tableau exports for EDA Questions 1, 2 and 3.
    """

    print("\n" + "=" * 65)
    print("KENYAN DIGITAL BANKING CUSTOMER VOICE INTELLIGENCE")
    print("TABLEAU DATA EXPORT")
    print("=" * 65)

    try:

        # Step 1: Load the required processed datasets.
        df, df_annot = load_input_data()

        # Step 2: Generate EDA Question 1 exports.
        q1_exports = export_eda_q1(df)

        # Step 3: Generate EDA Question 2 exports.
        q2_exports = export_eda_q2(df, df_annot)

        # Step 4: Retrieve the prepared Q2 annotation dataset.
        # Q3 uses this dataset as its input.
        df_q2 = q2_exports[
            "eda_q2_cleaned_annotations.csv"
        ]

        # Step 5: Generate EDA Question 3 exports.
        q3_exports = export_eda_q3(df_q2)

        # Step 6: Combine all six Tableau datasets.
        all_exports = {
            **q1_exports,
            **q2_exports,
            **q3_exports
        }

        # Step 7: Validate all datasets before saving.
        validate_exports(all_exports)

        # Step 8: Save all validated CSV files.
        save_exports(all_exports)

        # Display successful completion.
        print("\n" + "=" * 65)
        print("TABLEAU EXPORT COMPLETED SUCCESSFULLY")
        print("=" * 65)

        print(f"Total datasets exported: {len(all_exports)}")

        for filename in all_exports:
            print(f"  - {filename}")

        print(f"\nOutput directory: {PROCESSED_DIR}")

        print("=" * 65)

    except (FileNotFoundError, ValueError, TypeError, KeyError) as error:

        print("\n" + "=" * 65)
        print("TABLEAU EXPORT FAILED")
        print("=" * 65)

        print(f"Reason: {error}")

        sys.exit(1)

    except Exception as error:

        print("\nUNEXPECTED EXPORT ERROR")
        print(f"Reason: {error}")

        raise


if __name__ == "__main__":
    main()
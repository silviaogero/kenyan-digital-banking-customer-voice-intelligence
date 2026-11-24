
"""Raw -> processed ("anonymised working") dataset.

This is the single, tested implementation of what notebook 04 explores step by
step. The notebook keeps the inspection cells; the transformation lives here so
the notebook, the pipeline and the tests cannot drift apart.
"""

from __future__ import annotations

import pandas as pd
import emoji

from src.config import (
    IDENTIFYING_COLUMNS,
    RAW_REQUIRED_COLUMNS,
    RAW_CSV,
    PROCESSED_CSV,
)

from src.preprocessing.pii import (
    build_common_words,
    mask_series,
)


REDUNDANT_COLUMNS = ["reviewCreatedVersion"]

PROCESSED_COLUMNS = [
    "reviewId",
    "content",
    "content_emoji_text",
    "score",
    "thumbsUpCount",
    "at",
    "replyContent",
    "repliedAt",
    "appVersion",
    "app_name",
    "review_length",
]


def prepare_processed(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Return the anonymised working dataset built from the raw scrape."""

    # 1. Check that the required raw columns exist.
    missing = [c for c in RAW_REQUIRED_COLUMNS if c not in raw_df.columns]

    if missing:
        raise ValueError(f"Raw data is missing required columns: {missing}")

    df = raw_df.copy()

    # 2. Keep reviewer names temporarily for PII masking.
    names = df["userName"] if "userName" in df.columns else None

    common_words = build_common_words(df["content"])

    # 3. Mask the reviewer's own name in review text.
    df["content"] = mask_series(
        df["content"],
        names,
        common_words=common_words,
        require_capitalised=True,
    )

    # 4. Mask names and contact details in developer replies.
    if "replyContent" in df.columns:
        df["replyContent"] = mask_series(
            df["replyContent"],
            names,
            greeting=True,
            common_words=common_words,
        )

    # 5. Standardise whitespace.
    for column in ("content", "replyContent"):
        if column in df.columns:
            df[column] = (
                df[column]
                .astype("string")
                .str.replace(r"\s+", " ", regex=True)
                .str.strip()
                .astype(object)
            )

    # 6. Calculate review length after cleaning.
    df["review_length"] = df["content"].str.len()

    # 7. Create emoji text representation without changing original content.
    df["content_emoji_text"] = df["content"].apply(
        lambda text: emoji.demojize(text) if isinstance(text, str) else text
    )

    # 8. Convert date columns to datetime.
    for column in ("at", "repliedAt"):
        if column in df.columns:
            df[column] = pd.to_datetime(df[column], errors="coerce")

    # 9. Remove identifying and redundant columns.
    df = df.drop(
        columns=[
            c for c in IDENTIFYING_COLUMNS + REDUNDANT_COLUMNS
            if c in df.columns
        ]
    )

    # 10. Return columns in a consistent order.
    output_columns = [c for c in PROCESSED_COLUMNS if c in df.columns]

    return df[output_columns]


def main() -> None:
    """Run the preprocessing pipeline and save the processed dataset."""

    print("Loading raw dataset...")

    raw_df = pd.read_csv(
        RAW_CSV,
        encoding="utf-8-sig",
    )

    print("Raw dataset shape:", raw_df.shape)

    print("Preparing and anonymising reviews...")

    processed_df = prepare_processed(raw_df)

    PROCESSED_CSV.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    processed_df.to_csv(
        PROCESSED_CSV,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nPreprocessing completed successfully.")
    print("Processed dataset shape:", processed_df.shape)
    print("Columns:", processed_df.columns.tolist())
    print("Missing review text:", processed_df["content"].isna().sum())
    print("Saved to:", PROCESSED_CSV)


if __name__ == "__main__":
    main()

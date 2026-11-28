"""Draw the annotation samples reproducibly.

Two samples are drawn with the same method:

* the **1,200-review annotation sample** (400 per app) from the processed reviews, and
* the **120-review quality-assessment sample** (40 per app) from the repaired master workbook.

Within each app, reviews are sampled proportionally to the star-rating mix, using the
largest-remainder method so the quotas add up to exactly the requested size. A fixed seed
makes the draw repeatable: running it again on the same data gives the same reviews in the
same order.

Files that people have already annotated are never overwritten (``write_if_missing``).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from src.config import APPS, RANDOM_STATE

SAMPLE_PER_APP = 400
QA_SAMPLE_PER_APP = 40
REQUIRED_REVIEW_COLUMNS = ["reviewId", "app_name", "at", "score", "content"]

SAMPLE_COLUMNS = ["reviewId", "app_name", "at", "score", "content"]
SAMPLE_BLANK_COLUMNS = ["primary_category", "secondary_category", "text_suitability", "annotation_notes"]
ANNOTATOR_BLANK_COLUMNS = ["primary_category", "secondary_category", "annotation_notes"]


def allocate_quotas(rating_counts: pd.Series, size: int) -> pd.Series:
    """Split ``size`` across ratings in proportion to ``rating_counts`` (largest remainder).

    Example: counts 60/30/10 and size 10 gives 6/3/1. When the exact shares are not whole
    numbers, the leftover places go to the ratings with the largest fractional parts.
    """
    if size < 0 or rating_counts.sum() <= 0:
        raise ValueError("Cannot allocate a sample from an empty group.")
    exact = rating_counts / rating_counts.sum() * size
    quotas = np.floor(exact).astype(int)
    for rating in (exact - quotas).sort_values(ascending=False).index[: size - int(quotas.sum())]:
        quotas.loc[rating] += 1
    return quotas


def sample_one_app(app_data: pd.DataFrame, size: int, seed: int = RANDOM_STATE) -> pd.DataFrame:
    """Rating-proportional sample of ``size`` reviews from one app."""
    quotas = allocate_quotas(app_data["score"].value_counts().sort_index(), size)
    parts = [app_data[app_data["score"] == rating].sample(n=int(n), random_state=seed)
             for rating, n in quotas.items() if n > 0]
    return pd.concat(parts)


def validate_source(data: pd.DataFrame, per_app: int, apps=APPS) -> None:
    """Stop early if the data cannot support the requested sample."""
    missing = [c for c in REQUIRED_REVIEW_COLUMNS if c not in data.columns]
    if missing:
        raise ValueError(f"The review data is missing required columns: {missing}")
    counts = data["app_name"].value_counts()
    absent = [a for a in apps if a not in counts.index]
    if absent:
        raise ValueError(f"Expected applications missing from the data: {absent}")
    short = [a for a in apps if counts[a] < per_app]
    if short:
        raise ValueError(f"These applications have fewer than {per_app} reviews: {short}")
    if data["reviewId"].isna().any():
        raise ValueError("The review data contains missing review IDs.")
    if data["reviewId"].duplicated().any():
        raise ValueError("The review data contains duplicate review IDs.")


def draw_sample(data: pd.DataFrame, per_app: int, apps=APPS, seed: int = RANDOM_STATE) -> pd.DataFrame:
    """The sample: ``per_app`` reviews from each app, shuffled with the same seed."""
    validate_source(data, per_app, apps)
    parts = [sample_one_app(data[data["app_name"] == app].copy(), per_app, seed) for app in apps]
    sample = pd.concat(parts, ignore_index=True).sample(frac=1, random_state=seed).reset_index(drop=True)
    check_sample(sample, per_app, apps)
    return sample


def check_sample(sample: pd.DataFrame, per_app: int, apps=APPS) -> None:
    """Assertions the notebook made inline: right size, unique IDs, equal per app."""
    expected = per_app * len(apps)
    if len(sample) != expected:
        raise ValueError(f"Sample has {len(sample)} reviews, expected {expected}.")
    if sample["reviewId"].nunique() != expected:
        raise ValueError("Sample contains duplicate review IDs.")
    counts = sample["app_name"].value_counts().reindex(apps)
    if not (counts == per_app).all():
        raise ValueError(f"Reviews per app are not equal to {per_app}: {counts.to_dict()}")


def annotation_sample_table(sample: pd.DataFrame) -> pd.DataFrame:
    """The 1,200-review file with empty annotation columns, as handed to annotators."""
    table = sample[SAMPLE_COLUMNS].copy()
    for column in SAMPLE_BLANK_COLUMNS:
        table[column] = ""
    return table


def annotator_template(quality_sample: pd.DataFrame) -> pd.DataFrame:
    """The blank workbook given to annotators A and B (identical for both)."""
    table = quality_sample[SAMPLE_COLUMNS].copy()
    for column in ANNOTATOR_BLANK_COLUMNS:
        table[column] = ""
    return table


def write_if_missing(table: pd.DataFrame, path) -> str:
    """Create ``path`` only if it does not exist. Completed annotation files are never touched."""
    path = Path(path)
    if path.exists():
        return f"already exists, NOT overwritten: {path.name}"
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix.lower() == ".csv":
        table.to_csv(path, index=False)
    else:
        table.to_excel(path, index=False)
    return f"created: {path.name} ({len(table)} rows)"


def reproduces(drawn: pd.DataFrame, existing_ids) -> dict:
    """Does a fresh draw give the same reviews as an existing sample file?"""
    drawn_ids, existing = list(drawn["reviewId"].astype(str)), [str(i) for i in existing_ids]
    return {"same_reviews": set(drawn_ids) == set(existing), "same_order": drawn_ids == existing,
            "overlap": len(set(drawn_ids) & set(existing)), "drawn": len(drawn_ids), "existing": len(existing)}

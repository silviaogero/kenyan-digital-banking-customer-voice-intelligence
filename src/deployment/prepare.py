"""Clean the historical reviews and check the deployment tables.

Nothing here writes to the raw or training data; the functions only take DataFrames in
and return new ones.
"""

from __future__ import annotations

import pandas as pd

from src.deployment.schema import (
    APP_NAMES,
    CATEGORIES,
    REVIEW_COLUMNS,
    parse_rating,
    prepare_review_text,
    standardise_app_name,
)

# Names the source columns may have, in the order they are tried.
SOURCE_ALIASES = {
    "review_id": ["reviewId", "review_id"],
    "app_name": ["app_name", "appId", "app"],
    "review_text": ["content", "review_text"],
    "rating": ["score", "rating"],
    "review_date": ["at", "review_date"],
}


def to_canonical(source: pd.DataFrame) -> pd.DataFrame:
    """Pick the five needed columns out of the source file and give them standard names."""
    columns = {}
    for target, options in SOURCE_ALIASES.items():
        found = next((name for name in options if name in source.columns), None)
        if found is None:
            raise ValueError(
                f"No column found for '{target}'. Looked for {options}. "
                f"The file has: {list(source.columns)}"
            )
        columns[target] = source[found]
    return pd.DataFrame(columns)


def clean_reviews(canonical: pd.DataFrame):
    """Standardise the five fields and drop invalid records.

    Returns ``(clean, rejected)``. ``rejected`` keeps the original values and a
    ``reject_reason`` so nothing is dropped silently. Repeated texts from different
    reviewers are kept, because short reviews such as "good app" genuinely repeat; only
    a repeated ``review_id`` counts as a duplicate.
    """
    frame = canonical.copy()
    frame["review_id"] = frame["review_id"].fillna("").astype(str).str.strip()
    frame["app_name"] = frame["app_name"].map(standardise_app_name)
    frame["review_text"] = frame["review_text"].map(prepare_review_text)
    frame["rating"] = frame["rating"].map(parse_rating)
    dates = pd.to_datetime(frame["review_date"], errors="coerce", utc=True)
    frame["review_date"] = dates.dt.strftime("%Y-%m-%d")

    problems = {
        "missing review_id": frame["review_id"] == "",
        "unrecognised app_name": frame["app_name"].isna(),
        "empty review_text": frame["review_text"] == "",
        "invalid rating": frame["rating"].isna(),
        "invalid review_date": frame["review_date"].isna(),
    }
    invalid = pd.concat(problems.values(), axis=1).any(axis=1)

    repeated = pd.Series(False, index=frame.index)
    repeated[~invalid] = frame.loc[~invalid, "review_id"].duplicated(keep="first")
    problems["duplicate review_id"] = repeated
    reject_mask = invalid | repeated

    table = pd.DataFrame(problems)
    reasons = table.apply(
        lambda row: "; ".join(name for name, hit in row.items() if hit), axis=1
    ) if len(table) else pd.Series(dtype="string")

    rejected = canonical.loc[reject_mask].copy()
    rejected["review_text"] = rejected["review_text"].map(prepare_review_text)
    rejected["reject_reason"] = reasons[reject_mask]

    clean = frame.loc[~reject_mask, REVIEW_COLUMNS].copy()
    clean["rating"] = clean["rating"].astype("int64")
    clean = clean.sort_values(["review_date", "review_id"]).reset_index(drop=True)
    return clean, rejected.reset_index(drop=True)


def build_labels(labelled: pd.DataFrame) -> pd.DataFrame:
    """Turn the human-annotated reviews into the ``human_labels`` table.

    ``labelled`` needs ``reviewId`` and ``primary_category``; ``label_source`` is used when
    present.
    """
    if "label_source" in labelled.columns:
        source = labelled["label_source"].fillna("human_annotated").astype(str)
    else:
        source = pd.Series("human_annotated", index=labelled.index)
    labels = pd.DataFrame({
        "review_id": labelled["reviewId"].astype(str).str.strip(),
        "category": labelled["primary_category"].astype(str).str.strip(),
        "label_source": source,
    })
    return labels.sort_values("review_id").reset_index(drop=True)


def run_checks(reviews: pd.DataFrame, labels: pd.DataFrame, today: str | None = None) -> pd.DataFrame:
    """Validate the deployment tables. Returns one row per check: check, passed, detail."""
    today = today or pd.Timestamp.today().strftime("%Y-%m-%d")
    results = []

    def add(check, passed, detail=""):
        results.append({"check": check, "passed": bool(passed), "detail": detail})

    per_app = reviews["app_name"].value_counts().reindex(APP_NAMES).fillna(0).astype(int)
    add(
        "all three apps are present",
        (per_app > 0).all(),
        ", ".join(f"{name}: {count}" for name, count in per_app.items()),
    )
    add("app_name values are standardised", reviews["app_name"].isin(APP_NAMES).all(),
        f"{int((~reviews['app_name'].isin(APP_NAMES)).sum())} unknown")
    add("review_id is present and unique",
        reviews["review_id"].notna().all() and reviews["review_id"].is_unique,
        f"{int(reviews['review_id'].duplicated().sum())} duplicated")
    add("no blank review_text", (reviews["review_text"].astype(str).str.strip() != "").all(),
        f"{int((reviews['review_text'].astype(str).str.strip() == '').sum())} blank")
    add("ratings are whole numbers from 1 to 5", reviews["rating"].isin([1, 2, 3, 4, 5]).all(),
        f"{int((~reviews['rating'].isin([1, 2, 3, 4, 5])).sum())} invalid")

    dates = pd.to_datetime(reviews["review_date"], errors="coerce")
    add("review_date is valid and not in the future",
        dates.notna().all() and (dates <= pd.Timestamp(today)).all(),
        f"{int(dates.isna().sum())} unreadable, range {dates.min():%Y-%m-%d} to {dates.max():%Y-%m-%d}"
        if dates.notna().any() else "no readable dates")

    add("human labels have a unique review_id", labels["review_id"].is_unique,
        f"{int(labels['review_id'].duplicated().sum())} duplicated")
    missing = ~labels["review_id"].isin(reviews["review_id"])
    add("every human label belongs to a review in the dataset", not missing.any(),
        f"{int(missing.sum())} labelled reviews not found")
    unknown = sorted(set(labels["category"]) - set(CATEGORIES))
    add("human label categories are the known categories", not unknown,
        ("unknown: " + ", ".join(unknown)) if unknown else f"{labels['category'].nunique()} categories")

    return pd.DataFrame(results)

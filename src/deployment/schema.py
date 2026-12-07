"""Shared schema and field rules for the Sauti Insights deployment data.

The same rules are used for the historical reviews, for a single review typed into the
app, and for CSV uploads, so every review reaches the model in one consistent shape.
"""

from __future__ import annotations

import html
import re
import uuid

import pandas as pd

APP_NAMES = ["Equity Mobile", "KCB Mobile", "MCo-opCash Retail"]

CATEGORIES = [
    "APP_PERFORMANCE",
    "CUSTOMER_SUPPORT",
    "LOGIN_AUTHENTICATION",
    "OTHER / UNCLEAR",
    "POSITIVE_EXPERIENCE",
    "SERVICE_LIMITATIONS",
    "TRANSACTION_ISSUES",
]

CATEGORY_SOURCE_HUMAN = "human_annotated"
CATEGORY_SOURCE_MODEL = "model_prediction"
CATEGORY_SOURCE_NONE = "unlabelled"

# One row per review in historical_reviews.csv.
REVIEW_COLUMNS = ["review_id", "app_name", "review_text", "rating", "review_date"]

# One row per human-annotated review in human_labels.csv.
LABEL_COLUMNS = ["review_id", "category", "label_source"]

# Columns accepted in a CSV upload. Only the first two are required.
UPLOAD_REQUIRED_COLUMNS = ["review_text", "app_name"]
UPLOAD_OPTIONAL_COLUMNS = ["review_id", "rating", "review_date"]

# Other names a column may have in a raw export (for example a Google Play scrape), all lower case.
# The first name found for each standard column is used; the file is never edited on disk.
UPLOAD_COLUMN_ALIASES = {
    "review_text": ["content", "review", "text", "comment", "review text"],
    "app_name": ["appid", "app", "application", "bank"],
    "rating": ["score", "stars"],
    "review_date": ["at", "date", "review date", "timestamp"],
    "review_id": ["reviewid", "id"],
}

MAX_REVIEW_CHARS = 2000


def probability_column(category: str) -> str:
    """Column name that holds the predicted probability of one category."""
    return "prob_" + re.sub(r"\W+", "_", category).strip("_")


# One row per model prediction in model_predictions.csv.
PREDICTION_COLUMNS = [
    "review_id",
    "predicted_category",
    "confidence",
    *[probability_column(category) for category in CATEGORIES],
    "model_name",
    "predicted_at",
]


def _is_blank(value) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and pd.isna(value):
        return True
    return str(value).strip() == ""


def standardise_app_name(value):
    """Map any spelling or package id of the three apps to its standard name, else None."""
    if _is_blank(value):
        return None
    compact = re.sub(r"[^a-z0-9]", "", str(value).lower())
    if "equity" in compact:
        return "Equity Mobile"
    if "kcb" in compact:
        return "KCB Mobile"
    if "mcoop" in compact or "coopcash" in compact:
        return "MCo-opCash Retail"
    return None


_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_PHONE = re.compile(r"(?<!\d)(?:\+?254|0)[\s-]?[17]\d{2}[\s-]?\d{3}[\s-]?\d{3}(?!\d)")
_LONG_NUMBER = re.compile(r"(?<!\d)\d{9,}(?!\d)")


def mask_personal_info(text: str) -> str:
    """Replace emails, Kenyan phone numbers and long digit strings with placeholders."""
    text = _EMAIL.sub("[EMAIL]", text)
    text = _PHONE.sub("[PHONE]", text)
    return _LONG_NUMBER.sub("[NUMBER]", text)


def prepare_review_text(value) -> str:
    """Tidy review text for storage and for the model; an empty string means no usable text.

    Emojis, punctuation and case are kept, because they carry meaning.
    """
    if _is_blank(value):
        return ""
    text = html.unescape(str(value)).replace(" ", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return mask_personal_info(text)


def parse_rating(value):
    """Return the rating as an int from 1 to 5, or None if it is missing or invalid."""
    try:
        rating = float(value)
    except (TypeError, ValueError):
        return None
    if rating not in (1.0, 2.0, 3.0, 4.0, 5.0):
        return None
    return int(rating)


def parse_review_date(value):
    """Return the date as YYYY-MM-DD (UTC calendar date), or None if it cannot be read."""
    if _is_blank(value):
        return None
    stamp = pd.to_datetime(value, errors="coerce", utc=True)
    if pd.isna(stamp):
        return None
    return stamp.strftime("%Y-%m-%d")


def validate_new_review(review_text, app_name, rating=None, review_date=None, review_id=None):
    """Check one review submitted through the app.

    Returns ``(record, [])`` when valid, with the five standard fields, or ``(None, errors)``.
    Rating, date and id are optional; a new id is generated when none is given.
    """
    errors = []

    text = prepare_review_text(review_text)
    if not text:
        errors.append("review_text is empty")
    elif len(text) > MAX_REVIEW_CHARS:
        errors.append(f"review_text is longer than {MAX_REVIEW_CHARS} characters")

    app = standardise_app_name(app_name)
    if app is None:
        errors.append("app_name must be one of: " + ", ".join(APP_NAMES))

    clean_rating = None
    if not _is_blank(rating):
        clean_rating = parse_rating(rating)
        if clean_rating is None:
            errors.append("rating must be a whole number from 1 to 5")

    clean_date = None
    if not _is_blank(review_date):
        clean_date = parse_review_date(review_date)
        if clean_date is None:
            errors.append("review_date is not a valid date")

    if errors:
        return None, errors

    new_id = str(review_id).strip() if not _is_blank(review_id) else "new_" + uuid.uuid4().hex[:12]
    return {
        "review_id": new_id,
        "app_name": app,
        "review_text": text,
        "rating": clean_rating,
        "review_date": clean_date,
    }, []


def map_upload_columns(frame: pd.DataFrame):
    """Rename raw-export columns (content, score, at, appId ...) to the standard names.

    Returns ``(frame, mapping)`` where ``mapping`` lists ``{"from": ..., "to": ...}`` for
    each column that was renamed. A standard column already present is never replaced, and
    columns that are not needed (user names, photos, replies ...) are left out of the result.
    """
    frame = frame.copy()
    frame.columns = [str(column).strip().lower() for column in frame.columns]
    mapping = []
    for target, options in UPLOAD_COLUMN_ALIASES.items():
        if target in frame.columns:
            continue
        found = next((name for name in options if name in frame.columns), None)
        if found is not None:
            frame = frame.rename(columns={found: target})
            mapping.append({"from": found, "to": target})
    wanted = [column for column in [*UPLOAD_REQUIRED_COLUMNS, *UPLOAD_OPTIONAL_COLUMNS]
              if column in frame.columns]
    return frame[wanted], mapping


def validate_upload(upload: pd.DataFrame, default_app: str | None = None):
    """Check a CSV upload. Returns ``(accepted, rejected)`` as DataFrames.

    Raw exports are accepted: columns such as ``content``, ``score``, ``at`` and ``appId``
    are renamed to the standard names first (``accepted.attrs["column_mapping"]`` lists what
    was renamed) and extra columns such as user names are dropped. If the file has no app
    column, ``default_app`` supplies the app for every row.

    ``accepted`` has the five standard columns. ``rejected`` lists the row number, the
    original text and app, and why the row was refused.
    """
    frame, mapping = map_upload_columns(upload)
    if "app_name" not in frame.columns and default_app is not None:
        frame["app_name"] = default_app
        mapping.append({"from": "(chosen in the app)", "to": "app_name"})

    missing = [column for column in UPLOAD_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError("The upload is missing required column(s): " + ", ".join(missing))

    accepted, rejected = [], []
    for position, row in enumerate(frame.to_dict("records"), start=1):
        record, errors = validate_new_review(
            row.get("review_text"),
            row.get("app_name"),
            row.get("rating"),
            row.get("review_date"),
            row.get("review_id"),
        )
        if errors:
            rejected.append({
                "row": position,
                "review_text": row.get("review_text"),
                "app_name": row.get("app_name"),
                "error": "; ".join(errors),
            })
        else:
            record["_row"] = position
            accepted.append(record)

    accepted_frame = pd.DataFrame(accepted, columns=[*REVIEW_COLUMNS, "_row"])
    repeated = accepted_frame["review_id"].duplicated(keep="first")
    for _, row in accepted_frame[repeated].iterrows():
        rejected.append({
            "row": int(row["_row"]),
            "review_text": row["review_text"],
            "app_name": row["app_name"],
            "error": "duplicate review_id in the upload",
        })
    accepted_frame = accepted_frame[~repeated][REVIEW_COLUMNS].reset_index(drop=True)
    accepted_frame.attrs["column_mapping"] = mapping

    rejected_frame = pd.DataFrame(rejected, columns=["row", "review_text", "app_name", "error"])
    return accepted_frame, rejected_frame.sort_values("row").reset_index(drop=True)

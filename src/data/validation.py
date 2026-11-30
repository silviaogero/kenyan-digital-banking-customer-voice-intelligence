"""Checks that the raw scrape and the processed (anonymised) dataset are fit to use.

Notebooks 03 and 04 explore the data by eye; this module turns the same questions into
repeatable checks that return a PASS / WARN / FAIL table. ``FAIL`` means the data must not
be used as it is. ``WARN`` means something worth a look that does not stop the work.

    from src.data import validation as v
    checks = v.check_processed(processed_df, raw_df)
    v.require_pass(checks)            # raises if any check failed

Run both checks from the terminal with ``python -m scripts.validate_data``.
"""

from __future__ import annotations
import warnings
import pandas as pd

from src.config import APPS, IDENTIFYING_COLUMNS, RAW_REQUIRED_COLUMNS
from src.preprocessing.clean import PROCESSED_COLUMNS, REDUNDANT_COLUMNS
from src.preprocessing.pii import find_residual_pii

PASS, WARN, FAIL = "PASS", "WARN", "FAIL"
VALID_RATINGS = {1, 2, 3, 4, 5}
TEXT_COLUMNS_WITH_PII_RISK = ["content", "replyContent"]


class _Checks:
    """Collects check results into a table."""

    def __init__(self):
        self.rows = []

    def add(self, name: str, ok: bool, detail: str = "", warn_only: bool = False) -> bool:
        status = PASS if ok else (WARN if warn_only else FAIL)
        self.rows.append({"check": name, "result": status, "detail": detail if status != PASS else ""})
        return ok

    def table(self) -> pd.DataFrame:
        return pd.DataFrame(self.rows, columns=["check", "result", "detail"])


def safe_preview(df: pd.DataFrame, rows: int = 5, tail: bool = False) -> pd.DataFrame:
    """A few rows that are safe to show in a notebook.

    Drops the reviewer-identifying columns and the developer reply. In the raw data a reply
    usually opens with the reviewer's first name ("Hi Mwangi, ..."), so showing it would
    put a name into the notebook output, which is committed to GitHub.
    """
    hidden = [c for c in IDENTIFYING_COLUMNS + ["replyContent"] if c in df.columns]
    view = df.drop(columns=hidden)
    return view.tail(rows) if tail else view.head(rows)


# --------------------------------------------------------------------------- #
# Shared checks
# --------------------------------------------------------------------------- #
def _check_ids(c: _Checks, df: pd.DataFrame) -> None:
    c.add("reviewId: no missing values", not df["reviewId"].isna().any(), f"{int(df['reviewId'].isna().sum())} missing")
    dups = int(df["reviewId"].duplicated().sum())
    c.add("reviewId: no duplicates", dups == 0, f"{dups} duplicated")


def _check_ratings(c: _Checks, df: pd.DataFrame) -> None:
    score = pd.to_numeric(df["score"], errors="coerce")
    bad = int((~score.isin(VALID_RATINGS)).sum())
    c.add("score: every rating is a whole number from 1 to 5", bad == 0, f"{bad} invalid")


def _check_apps(c: _Checks, df: pd.DataFrame) -> None:
    unknown = sorted(set(df["app_name"].dropna().astype(str)) - set(APPS))
    missing = sorted(set(APPS) - set(df["app_name"].dropna().astype(str)))
    c.add("app_name: only the three expected apps", not unknown, f"unexpected: {unknown}")
    c.add("app_name: all three apps are present", not missing, f"missing: {missing}")


def _unparsable_dates(series: pd.Series) -> int:
    """Values that are present but cannot be read as dates."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)  # pandas warns when it cannot infer a format
        parsed = pd.to_datetime(series, errors="coerce")
    return int((series.notna() & parsed.isna()).sum())


def _blank_text(series: pd.Series) -> int:
    return int(series.isna().sum() + series.dropna().astype(str).str.strip().eq("").sum())


# --------------------------------------------------------------------------- #
# Raw data
# --------------------------------------------------------------------------- #
def check_raw(df: pd.DataFrame) -> pd.DataFrame:
    """Structural and quality checks on the raw Google Play scrape (notebooks 03 and 04)."""
    c = _Checks()
    missing = [col for col in RAW_REQUIRED_COLUMNS if col not in df.columns]
    c.add("required columns are present", not missing, f"missing: {missing}")
    if missing:
        return c.table()

    c.add("dataset is not empty", len(df) > 0, "0 rows")
    _check_ids(c, df)
    _check_ratings(c, df)
    _check_apps(c, df)
    bad_dates = _unparsable_dates(df["at"])
    c.add("at: every review date can be read", bad_dates == 0, f"{bad_dates} unreadable")
    if "repliedAt" in df.columns:
        bad_replies = _unparsable_dates(df["repliedAt"])
        c.add("repliedAt: every reply date can be read", bad_replies == 0, f"{bad_replies} unreadable")
    if "thumbsUpCount" in df.columns:
        negative = int((pd.to_numeric(df["thumbsUpCount"], errors="coerce") < 0).sum())
        c.add("thumbsUpCount: no negative counts", negative == 0, f"{negative} negative")
    blank = _blank_text(df["content"])
    c.add("content: no blank reviews", blank == 0, f"{blank} blank", warn_only=True)
    return c.table()


# --------------------------------------------------------------------------- #
# Processed data
# --------------------------------------------------------------------------- #
def _emoji_left(texts: pd.Series):
    """Rows of ``content_emoji_text`` that still contain an emoji, or None if the package is missing."""
    try:
        import emoji
    except ImportError:
        return None
    return int(sum(emoji.emoji_count(t) > 0 for t in texts.dropna().astype(str)))


def check_processed(df: pd.DataFrame, raw_df: pd.DataFrame | None = None) -> pd.DataFrame:
    """Checks on the processed dataset: schema, privacy, and agreement with the raw data."""
    c = _Checks()

    missing = [col for col in PROCESSED_COLUMNS if col not in df.columns]
    extra = [col for col in df.columns if col not in PROCESSED_COLUMNS]
    c.add("all processed columns are present", not missing, f"missing: {missing}")
    c.add("no unexpected columns", not extra, f"unexpected: {extra}")
    leaked = [col for col in IDENTIFYING_COLUMNS + REDUNDANT_COLUMNS if col in df.columns]
    c.add("userName, userImage and redundant columns are removed", not leaked, f"still present: {leaked}")
    if missing:
        return c.table()

    _check_ids(c, df)
    _check_ratings(c, df)
    _check_apps(c, df)
    bad_dates = _unparsable_dates(df["at"])
    c.add("at: every review date can be read", bad_dates == 0, f"{bad_dates} unreadable")
    bad_replies = _unparsable_dates(df["repliedAt"])
    c.add("repliedAt: every reply date can be read", bad_replies == 0, f"{bad_replies} unreadable")

    blank = _blank_text(df["content"])
    c.add("content: no blank reviews", blank == 0, f"{blank} blank")
    expected_length = df["content"].astype("string").str.len()
    stored_length = pd.to_numeric(df["review_length"], errors="coerce")
    wrong = int((expected_length.notna() & (expected_length != stored_length)).sum())
    c.add("review_length matches the cleaned text", wrong == 0, f"{wrong} differ")

    for column in TEXT_COLUMNS_WITH_PII_RISK:
        found = find_residual_pii(df[column])
        total = sum(found.values())
        c.add(f"{column}: no emails, phone numbers, long numbers or greeting names", total == 0, str(found))

    left = _emoji_left(df["content_emoji_text"])
    if left is None:
        c.add("content_emoji_text: no emoji left", False, "skipped: the 'emoji' package is not installed", warn_only=True)
    else:
        c.add("content_emoji_text: no emoji left", left == 0, f"{left} rows still contain an emoji", warn_only=True)

    if raw_df is not None and "reviewId" in raw_df.columns:
        c.add("row count matches the raw data", len(df) == len(raw_df), f"{len(df)} processed vs {len(raw_df)} raw")
        same_ids = set(df["reviewId"].astype(str)) == set(raw_df["reviewId"].astype(str))
        c.add("reviewIds match the raw data", same_ids, "the two files do not hold the same reviews")
        if same_ids and not df["reviewId"].duplicated().any() and not raw_df["reviewId"].duplicated().any():
            a = df.assign(reviewId=df["reviewId"].astype(str)).set_index("reviewId")
            b = raw_df.assign(reviewId=raw_df["reviewId"].astype(str)).set_index("reviewId").reindex(a.index)
            changed = int((pd.to_numeric(a["score"], errors="coerce") != pd.to_numeric(b["score"], errors="coerce")).sum())
            c.add("ratings are unchanged from the raw data", changed == 0, f"{changed} differ")
    return c.table()


# --------------------------------------------------------------------------- #
# Helpers for notebooks and scripts
# --------------------------------------------------------------------------- #
def failures(checks: pd.DataFrame) -> pd.DataFrame:
    return checks[checks["result"] == FAIL]


def require_pass(checks: pd.DataFrame) -> None:
    """Raise if any check failed. Warnings do not stop the work."""
    bad = failures(checks)
    if not bad.empty:
        raise ValueError("Data validation failed:\n" + bad.to_string(index=False))

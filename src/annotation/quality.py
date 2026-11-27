"""Annotation quality assessment: how well do two independent annotators agree?

The 120-review quality sample (40 per app) was labelled independently by annotators A and
B. This module checks that the two files are comparable, measures agreement for the
primary and secondary categories, and manages the disagreement logs in which the team
recorded the final decision for each disagreement.

Why Cohen's kappa and not only percentage agreement
---------------------------------------------------
Two annotators agree by chance more often when one label dominates. In this sample 60% of
reviews are positive, and 87% of reviews have no secondary category, so a high percentage
agreement can hide weak agreement on the cases that matter. Kappa subtracts the agreement
expected by chance; per-category agreement shows where the annotators actually differ.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from src.config import (
    CATEGORIES,
    NO_SECONDARY,
    PRIMARY_DISAGREEMENT_LOG,
    QA_ANNOTATOR_A_XLSX,
    QA_ANNOTATOR_B_XLSX,
    RANDOM_STATE,
    SECONDARY_DISAGREEMENT_LOG,
)

PRIMARY = "primary_category"
SECONDARY = "secondary_category"
REQUIRED_COLUMNS = ["reviewId", "app_name", "content", PRIMARY, SECONDARY]


# --------------------------------------------------------------------------- #
# Loading and validation
# --------------------------------------------------------------------------- #
def load_annotator_files(path_a=QA_ANNOTATOR_A_XLSX, path_b=QA_ANNOTATOR_B_XLSX):
    """Read both annotators' workbooks."""
    for path in (path_a, path_b):
        if not Path(path).exists():
            raise FileNotFoundError(f"Annotator file not found: {path}")
    return pd.read_excel(path_a), pd.read_excel(path_b)


def validate_pair(a: pd.DataFrame, b: pd.DataFrame, allowed_categories=CATEGORIES,
                  expected_per_app: int | None = 40) -> pd.DataFrame:
    """Checks that the two workbooks can be compared. Returns a PASS / FAIL table."""
    rows = []

    def add(check, ok, detail=""):
        rows.append({"check": check, "result": "PASS" if ok else "FAIL", "detail": detail})

    for name, df in (("A", a), ("B", b)):
        missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        add(f"Annotator {name} has the required columns", not missing, f"missing: {missing}" if missing else "")
    if rows and any(r["result"] == "FAIL" for r in rows):
        return pd.DataFrame(rows)  # cannot continue without the columns

    for name, df in (("A", a), ("B", b)):
        dup = int(df["reviewId"].duplicated().sum())
        add(f"Annotator {name}: review IDs are unique", dup == 0, f"{dup} duplicated")
        empty = int(df[PRIMARY].isna().sum())
        add(f"Annotator {name}: every review has a primary category", empty == 0, f"{empty} missing")
        bad = sorted(set(df[PRIMARY].dropna()) - set(allowed_categories))
        add(f"Annotator {name}: primary categories are valid", not bad, f"invalid: {bad}" if bad else "")
        bad2 = sorted(set(df[SECONDARY].dropna()) - set(allowed_categories))
        add(f"Annotator {name}: secondary categories are valid", not bad2, f"invalid: {bad2}" if bad2 else "")
        same = int((df[SECONDARY].notna() & (df[SECONDARY] == df[PRIMARY])).sum())
        add(f"Annotator {name}: secondary differs from primary", same == 0, f"{same} reviews repeat the primary")

    only_a, only_b = set(a["reviewId"]) - set(b["reviewId"]), set(b["reviewId"]) - set(a["reviewId"])
    add("Both annotators labelled the same reviews", not only_a and not only_b,
        f"only in A: {len(only_a)}, only in B: {len(only_b)}")

    joined = a[["reviewId", "content", "app_name"]].merge(b[["reviewId", "content", "app_name"]], on="reviewId",
                                                           suffixes=("_A", "_B"))
    text_diff = int((joined["content_A"] != joined["content_B"]).sum())
    add("Review text is identical in both files", text_diff == 0, f"{text_diff} differ")
    app_diff = int((joined["app_name_A"] != joined["app_name_B"]).sum())
    add("App name is identical in both files", app_diff == 0, f"{app_diff} differ")

    if expected_per_app is not None:
        counts = a["app_name"].value_counts()
        ok = bool((counts == expected_per_app).all())
        add(f"Sample has {expected_per_app} reviews per app", ok, counts.to_dict())
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# Primary category agreement
# --------------------------------------------------------------------------- #
def merge_primary(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """One row per review with both annotators' primary category."""
    merged = a[["reviewId", "app_name", "content", PRIMARY]].merge(
        b[["reviewId", PRIMARY]], on="reviewId", how="inner", suffixes=("_A", "_B"), validate="one_to_one")
    merged["agreement"] = merged[f"{PRIMARY}_A"] == merged[f"{PRIMARY}_B"]
    return merged


def expected_agreement(y_a, y_b) -> float:
    """Agreement expected by chance given how often each annotator uses each label."""
    y_a, y_b = pd.Series(list(y_a)), pd.Series(list(y_b))
    labels = set(y_a) | set(y_b)
    pa, pb = y_a.value_counts(normalize=True), y_b.value_counts(normalize=True)
    return float(sum(pa.get(c, 0.0) * pb.get(c, 0.0) for c in labels))


def agreement_summary(y_a, y_b) -> dict:
    """Percentage agreement, chance agreement and Cohen's kappa for two label lists."""
    y_a, y_b = pd.Series(list(y_a)), pd.Series(list(y_b))
    agree = int((y_a == y_b).sum())
    return {
        "reviews": len(y_a),
        "agreements": agree,
        "disagreements": len(y_a) - agree,
        "percent_agreement": round(agree / len(y_a) * 100, 2),
        "chance_agreement_percent": round(expected_agreement(y_a, y_b) * 100, 2),
        "kappa": round(float(cohen_kappa_score(y_a, y_b)), 3),
    }


def kappa_confidence_interval(y_a, y_b, n_boot: int = 2000, level: float = 0.95, seed: int = RANDOM_STATE):
    """Percentile bootstrap interval for kappa (resampling reviews).

    With only 120 reviews kappa is imprecise; the interval shows how much.
    """
    y_a, y_b = np.asarray(list(y_a)), np.asarray(list(y_b))
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(y_a), len(y_a))
        if len(set(y_a[idx]) | set(y_b[idx])) < 2:
            continue  # kappa is undefined when only one label appears
        values.append(cohen_kappa_score(y_a[idx], y_b[idx]))
    alpha = (1 - level) / 2
    return round(float(np.quantile(values, alpha)), 3), round(float(np.quantile(values, 1 - alpha)), 3)


def interpret_kappa(kappa: float) -> str:
    """Landis and Koch (1977) verbal labels for kappa."""
    kappa = round(float(kappa), 2)  # the bands are defined on two decimals: 0.804 counts as 0.80
    if kappa < 0:
        return "poor (worse than chance)"
    for upper, label in [(0.20, "slight"), (0.40, "fair"), (0.60, "moderate"), (0.80, "substantial")]:
        if kappa <= upper:
            return label
    return "almost perfect"


def confusion_table(df: pd.DataFrame, col_a=f"{PRIMARY}_A", col_b=f"{PRIMARY}_B") -> pd.DataFrame:
    return pd.crosstab(df[col_a], df[col_b], rownames=["Annotator A"], colnames=["Annotator B"])


def disagreement_patterns(df: pd.DataFrame, col_a=f"{PRIMARY}_A", col_b=f"{PRIMARY}_B") -> pd.DataFrame:
    """Which pairs of categories the annotators confuse, ignoring who said which."""
    dis = df[df[col_a] != df[col_b]]
    pairs = dis.apply(lambda r: " / ".join(sorted([r[col_a], r[col_b]])), axis=1)
    return pairs.value_counts().rename_axis("category pair").reset_index(name="reviews")


def agreement_by_group(df: pd.DataFrame, group_col: str = "app_name") -> pd.DataFrame:
    """Percentage agreement within each group (by default each app)."""
    out = df.groupby(group_col)["agreement"].agg(reviews="size", agreements="sum").reset_index()
    out["percent_agreement"] = (out["agreements"] / out["reviews"] * 100).round(1)
    return out


def category_agreement(df: pd.DataFrame, col_a=f"{PRIMARY}_A", col_b=f"{PRIMARY}_B") -> pd.DataFrame:
    """Agreement per category.

    ``specific_agreement`` = 2 x (reviews both gave this label) / (A's uses + B's uses).
    It answers: when one annotator picks this category, how often does the other?
    """
    rows = []
    for category in sorted(set(df[col_a]) | set(df[col_b])):
        n_a, n_b = int((df[col_a] == category).sum()), int((df[col_b] == category).sum())
        both = int(((df[col_a] == category) & (df[col_b] == category)).sum())
        rows.append({"category": category, "labelled_by_A": n_a, "labelled_by_B": n_b, "both_agree": both,
                     "specific_agreement": round(2 * both / (n_a + n_b), 3) if (n_a + n_b) else np.nan})
    return pd.DataFrame(rows).sort_values("labelled_by_A", ascending=False).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Secondary category agreement
# --------------------------------------------------------------------------- #
def compare_secondary(a: pd.DataFrame, b: pd.DataFrame) -> pd.DataFrame:
    """Secondary categories side by side; a blank secondary becomes NO_SECONDARY_CATEGORY."""
    merged = a[["reviewId", "app_name", "content", SECONDARY]].merge(
        b[["reviewId", SECONDARY]], on="reviewId", how="inner", suffixes=("_A", "_B"), validate="one_to_one")
    for col in (f"{SECONDARY}_A", f"{SECONDARY}_B"):
        merged[col] = merged[col].fillna(NO_SECONDARY)
    merged["agreement"] = merged[f"{SECONDARY}_A"] == merged[f"{SECONDARY}_B"]
    return merged


def secondary_summary(sec: pd.DataFrame) -> dict:
    """Secondary agreement, including the figure that excludes reviews both left blank."""
    col_a, col_b = f"{SECONDARY}_A", f"{SECONDARY}_B"
    both_blank = (sec[col_a] == NO_SECONDARY) & (sec[col_b] == NO_SECONDARY)
    any_secondary = sec[~both_blank]
    overall = agreement_summary(sec[col_a], sec[col_b])
    agree_any = int(any_secondary["agreement"].sum())
    return {
        **overall,
        "both_left_blank": int(both_blank.sum()),
        "reviews_with_any_secondary": len(any_secondary),
        "agree_among_those": agree_any,
        "percent_agreement_among_those": round(agree_any / len(any_secondary) * 100, 1) if len(any_secondary) else np.nan,
    }


def classify_secondary_disagreement(row) -> str:
    if NO_SECONDARY in (row[f"{SECONDARY}_A"], row[f"{SECONDARY}_B"]):
        return "One annotator assigned a secondary category; the other left it blank"
    return "Both annotators selected different secondary categories"


# --------------------------------------------------------------------------- #
# Disagreement logs
# --------------------------------------------------------------------------- #
def build_primary_log(merged: pd.DataFrame) -> pd.DataFrame:
    """A blank log for the team to resolve each primary-category disagreement."""
    log = merged.loc[~merged["agreement"], ["reviewId", "app_name", "content", f"{PRIMARY}_A", f"{PRIMARY}_B"]].copy()
    for col in ("disagreement_reason", "final_category", "resolution_notes"):
        log[col] = ""
    return log.reset_index(drop=True)


def build_secondary_log(sec: pd.DataFrame) -> pd.DataFrame:
    log = sec.loc[~sec["agreement"]].copy()
    for col in ("disagreement_reason", "final_secondary_category", "resolution_notes"):
        log[col] = ""
    return log.reset_index(drop=True)


def write_log(log: pd.DataFrame, path, resolution_column: str, overwrite: bool = False, force: bool = False) -> str:
    """Write a disagreement log without destroying the team's decisions.

    * If the file does not exist it is created.
    * If it exists it is left alone, unless ``overwrite`` is True.
    * Even with ``overwrite`` a file that already contains resolved decisions is refused
      unless ``force`` is True. These logs hold hand-written final categories and notes;
      the original notebook overwrote them every time it was re-run.
    """
    path = Path(path)
    if path.exists():
        if not overwrite:
            return f"kept existing file (not overwritten): {path.name}"
        existing = pd.read_excel(path)
        resolved = int(existing.get(resolution_column, pd.Series(dtype=object)).notna().sum())
        if resolved and not force:
            raise PermissionError(
                f"{path.name} already holds {resolved} resolved decisions. Refusing to overwrite; "
                "copy the file first and pass force=True if you really mean it.")
    path.parent.mkdir(parents=True, exist_ok=True)
    log.to_excel(path, index=False)
    return f"written: {path.name}"


def read_log(path) -> pd.DataFrame:
    return pd.read_excel(path)


def log_matches_current_disagreements(log: pd.DataFrame, merged: pd.DataFrame) -> dict:
    """Is the saved primary log still about the same reviews and annotator labels?"""
    current = merged.loc[~merged["agreement"], ["reviewId", f"{PRIMARY}_A", f"{PRIMARY}_B"]]
    cols = ["reviewId", f"{PRIMARY}_A", f"{PRIMARY}_B"]
    left = set(map(tuple, log[cols].astype(str).values))
    right = set(map(tuple, current[cols].astype(str).values))
    return {"in_log": len(left), "current_disagreements": len(right),
            "only_in_log": len(left - right), "only_in_current": len(right - left), "matches": left == right}


def resolution_summary(log: pd.DataFrame, final_column: str = "final_category",
                       col_a=f"{PRIMARY}_A", col_b=f"{PRIMARY}_B", allowed=CATEGORIES) -> dict:
    """How the team resolved the disagreements: sided with A, with B, or chose a third label."""
    final = log[final_column].astype("string").str.strip()
    resolved = final.notna() & (final != "")
    n = int(resolved.sum())
    sided_a = int((resolved & (final == log[col_a])).sum())
    sided_b = int((resolved & (final == log[col_b])).sum())
    return {
        "disagreements": len(log), "resolved": n, "unresolved": len(log) - n,
        "final_equals_A": sided_a, "final_equals_B": sided_b,
        "final_is_a_third_label": n - sided_a - sided_b,
        "invalid_final_labels": sorted(set(final[resolved]) - set(allowed)),
    }


def compare_with_reconciled(log: pd.DataFrame, reconciled: pd.DataFrame, final_column: str = "final_category") -> pd.DataFrame:
    """Did the resolved labels reach the reconciled workbook used for modelling?"""
    cols = reconciled[["reviewId", PRIMARY]].rename(columns={PRIMARY: "reconciled_primary_category"})
    out = log[["reviewId", final_column]].merge(cols, on="reviewId", how="left")
    out["in_reconciled_workbook"] = out["reconciled_primary_category"].notna()
    out["matches_decision"] = out[final_column] == out["reconciled_primary_category"]
    return out

"""Reconcile the annotation sources into the final labelled dataset.

Inputs
------
* the repaired master workbook: review text and the first manual labels for all 1,200 reviews
* annotators A and B: independent labels for the 120-review quality sample
* the primary and secondary disagreement logs: the team's final decision for each disagreement

Steps
-----
1. Check that all sources describe the same reviews.
2. Compare A and B. Where they agree the agreed label stands; where they disagree the
   decision in the log is used. Any disagreement without a decision stops the process.
3. Build the reconciled workbook, or, if one already exists, load it: it is the source of
   truth because it also holds the second review of the other 1,080 reviews.
4. Consolidate ``FEES_CHARGES`` into ``TRANSACTION_ISSUES``.
5. Verify the result and export it safely (written to a temporary file, checked, then moved).

The existing reconciled workbook is only rewritten when its content would actually change.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pandas as pd

from src.config import LABELLED_DIR, RARE_CLASS_MERGE, RECONCILED_CATEGORIES

PRIMARY, SECONDARY = "primary_category", "secondary_category"
RECONCILED_SHEET = "reconciled_annotations"
REPORT_XLSX = LABELLED_DIR / "annotation_reconciliation_report.xlsx"
CATEGORY_MAPPING = dict(RARE_CLASS_MERGE)
EXPECTED_QA_REVIEWS = 120


# --------------------------------------------------------------------------- #
# Normalisation
# --------------------------------------------------------------------------- #
def normalise_primary(value):
    """Trimmed text, or None for a blank."""
    if pd.isna(value) or str(value).strip() == "":
        return None
    return str(value).strip()


def normalise_secondary(value):
    """Trimmed text, or None when the annotator assigned no secondary category."""
    if pd.isna(value) or str(value).strip().upper() in {"", "NO_SECONDARY_CATEGORY"}:
        return None
    return str(value).strip()


def standardise_ids(*tables: pd.DataFrame) -> None:
    for table in tables:
        table["reviewId"] = table["reviewId"].astype(str).str.strip()


# --------------------------------------------------------------------------- #
# Step 1: source checks
# --------------------------------------------------------------------------- #
def check_sources(master, annotator_a, annotator_b, primary_log, secondary_log,
                  expected_qa: int = EXPECTED_QA_REVIEWS) -> pd.DataFrame:
    """PASS / FAIL table for the structure of the five source tables (IDs are standardised in place)."""
    rows = []

    def add(check, ok, detail=""):
        rows.append({"check": check, "result": "PASS" if ok else "FAIL", "detail": detail})

    required = {
        "Annotator A": (annotator_a, {"reviewId", PRIMARY, SECONDARY}),
        "Annotator B": (annotator_b, {"reviewId", PRIMARY, SECONDARY}),
        "Primary log": (primary_log, {"reviewId", "final_category"}),
        "Secondary log": (secondary_log, {"reviewId", "final_secondary_category"}),
    }
    for name, (table, columns) in required.items():
        missing = sorted(columns - set(table.columns))
        add(f"{name} has the required columns", not missing, f"missing: {missing}" if missing else "")
    if any(r["result"] == "FAIL" for r in rows):
        return pd.DataFrame(rows)

    standardise_ids(master, annotator_a, annotator_b, primary_log, secondary_log)
    for name, table in {"Repaired master": master, "Annotator A": annotator_a, "Annotator B": annotator_b,
                        "Primary log": primary_log, "Secondary log": secondary_log}.items():
        dup = int(table["reviewId"].duplicated().sum())
        add(f"{name}: no duplicate review IDs", dup == 0, f"{dup} duplicated")

    a_ids, b_ids, master_ids = set(annotator_a["reviewId"]), set(annotator_b["reviewId"]), set(master["reviewId"])
    add("Annotators A and B have the same reviews", a_ids == b_ids, f"A only: {len(a_ids - b_ids)}, B only: {len(b_ids - a_ids)}")
    add("Quality-sample reviews exist in the repaired master", a_ids <= master_ids, f"{len(a_ids - master_ids)} missing")
    add(f"Quality sample has {expected_qa} reviews", len(a_ids) == expected_qa, f"found {len(a_ids)}")

    for name, table in (("Annotator A", annotator_a), ("Annotator B", annotator_b)):
        blank = int(table[PRIMARY].apply(normalise_primary).isna().sum())
        add(f"{name}: every primary category is filled in", blank == 0,
            f"{blank} blank (recover the completed workbook; blanks cannot be recreated)" if blank else "")

    add("Primary log reviews are inside the quality sample", set(primary_log["reviewId"]) <= a_ids,
        f"{len(set(primary_log['reviewId']) - a_ids)} outside")
    add("Secondary log reviews are inside the quality sample", set(secondary_log["reviewId"]) <= a_ids,
        f"{len(set(secondary_log['reviewId']) - a_ids)} outside")
    return pd.DataFrame(rows)


def require_pass(checks: pd.DataFrame) -> None:
    failed = checks[checks["result"] == "FAIL"]
    if not failed.empty:
        raise ValueError("Source checks failed:\n" + failed.to_string(index=False))


# --------------------------------------------------------------------------- #
# Step 2: compare and decide
# --------------------------------------------------------------------------- #
def compare_annotators(annotator_a: pd.DataFrame, annotator_b: pd.DataFrame) -> pd.DataFrame:
    """One row per reviewed review with A's and B's normalised labels and whether they match."""
    a = annotator_a[["reviewId", PRIMARY, SECONDARY]].rename(columns={PRIMARY: "primary_A", SECONDARY: "secondary_A"})
    b = annotator_b[["reviewId", PRIMARY, SECONDARY]].rename(columns={PRIMARY: "primary_B", SECONDARY: "secondary_B"})
    comparison = a.merge(b, on="reviewId", how="inner", validate="one_to_one")
    for column in ("primary_A", "primary_B"):
        comparison[column] = comparison[column].apply(normalise_primary)
    for column in ("secondary_A", "secondary_B"):
        comparison[column] = comparison[column].apply(normalise_secondary)
    comparison["primary_A_equals_B"] = comparison["primary_A"] == comparison["primary_B"]
    comparison["secondary_A_equals_B"] = (comparison["secondary_A"].fillna("__NONE__")
                                          == comparison["secondary_B"].fillna("__NONE__"))
    return comparison


def secondary_difference_type(row) -> str:
    a_value, b_value = row["secondary_A"], row["secondary_B"]
    if a_value is not None and b_value is not None:
        return "Different secondary categories"
    if a_value is not None:
        return "Annotator A assigned; Annotator B assigned none"
    return "Annotator B assigned; Annotator A assigned none"


def check_logs_cover_disagreements(comparison, primary_log, secondary_log) -> pd.DataFrame:
    """The logs must list exactly the reviews where the annotators differ."""
    rows = []
    for name, ids, log in (
        ("Primary log", set(comparison.loc[~comparison["primary_A_equals_B"], "reviewId"]), primary_log),
        ("Secondary log", set(comparison.loc[~comparison["secondary_A_equals_B"], "reviewId"]), secondary_log),
    ):
        logged = set(log["reviewId"])
        rows.append({"check": f"{name} lists exactly the observed disagreements",
                     "result": "PASS" if ids == logged else "FAIL",
                     "detail": f"observed {len(ids)}, logged {len(logged)}, "
                               f"unlogged {len(ids - logged)}, extra {len(logged - ids)}"})
    return pd.DataFrame(rows)


def build_reconciliation(comparison, primary_log, secondary_log) -> pd.DataFrame:
    """Final primary and secondary decision for every reviewed review.

    Raises ``ValueError`` if any disagreement has no decision in its log.
    """
    primary_map = primary_log.set_index("reviewId")["final_category"].to_dict()
    secondary_map = secondary_log.set_index("reviewId")["final_secondary_category"].to_dict()
    result = comparison[["reviewId", "primary_A", "primary_B", "secondary_A", "secondary_B",
                         "primary_A_equals_B", "secondary_A_equals_B"]].copy()

    def decide_primary(row):
        if row["primary_A_equals_B"]:
            return pd.Series([row["primary_A"], "Annotators agreed"])
        resolved = normalise_primary(primary_map.get(row["reviewId"]))
        return pd.Series([resolved, "Group resolution" if resolved else "UNRESOLVED"])

    def decide_secondary(row):
        if row["secondary_A_equals_B"]:
            agreed = normalise_secondary(row["secondary_A"])  # None may arrive as NaN inside a row
            return pd.Series([agreed, "Annotators agreed"])
        if row["reviewId"] not in secondary_map or pd.isna(secondary_map[row["reviewId"]]) \
                or str(secondary_map[row["reviewId"]]).strip() == "":
            return pd.Series([None, "UNRESOLVED"])
        resolved = normalise_secondary(secondary_map[row["reviewId"]])
        # NO_SECONDARY_CATEGORY is a valid decision, stored as blank.
        return pd.Series([resolved, "Group resolution" if resolved else "Group resolution: no secondary category"])

    result[["final_primary", "primary_status"]] = result.apply(decide_primary, axis=1)
    result[["final_secondary", "secondary_status"]] = result.apply(decide_secondary, axis=1)

    result = result.drop(columns=["primary_A_equals_B", "secondary_A_equals_B"])
    unresolved_p = int((result["primary_status"] == "UNRESOLVED").sum())
    unresolved_s = int((result["secondary_status"] == "UNRESOLVED").sum())
    if unresolved_p or unresolved_s:
        raise ValueError(f"Reconciliation contains unresolved decisions. Primary: {unresolved_p}; "
                         f"Secondary: {unresolved_s}. Review the disagreement logs before proceeding.")
    return result


# --------------------------------------------------------------------------- #
# Step 3 and 4: reconciled dataset and category consolidation
# --------------------------------------------------------------------------- #
def consolidate_categories(reconciled: pd.DataFrame, mapping: dict | None = None):
    """Merge categories (FEES_CHARGES into TRANSACTION_ISSUES). Safe to run repeatedly.

    Returns the new table and how many primary and secondary labels were changed.
    """
    mapping = CATEGORY_MAPPING if mapping is None else mapping
    out = reconciled.copy()
    counts = {"primary": int(out[PRIMARY].isin(mapping).sum()), "secondary": int(out[SECONDARY].isin(mapping).sum())}
    out[PRIMARY] = out[PRIMARY].replace(mapping)
    out[SECONDARY] = out[SECONDARY].replace(mapping)
    return out, counts


def structural_problems(reconciled: pd.DataFrame, master: pd.DataFrame) -> list[str]:
    """Reasons an existing reconciled workbook cannot be trusted as the source of truth."""
    missing = {"reviewId", "content", PRIMARY, SECONDARY} - set(reconciled.columns)
    if missing:
        return [f"missing required columns: {sorted(missing)}"]
    problems = []
    if reconciled["reviewId"].isna().any():
        problems.append("blank review IDs")
    if reconciled["reviewId"].duplicated().any():
        problems.append("duplicate review IDs")
    if len(reconciled) != len(master):
        problems.append(f"{len(reconciled)} records, master has {len(master)}")
    if set(reconciled["reviewId"].astype(str)) != set(master["reviewId"].astype(str)):
        problems.append("review IDs differ from the repaired master")
    else:
        text = lambda t: t.assign(reviewId=t["reviewId"].astype(str)).set_index("reviewId")["content"].astype("string").fillna("").sort_index()
        if not text(master).equals(text(reconciled)):
            problems.append("review text differs from the repaired master")
    return problems


def load_or_create_reconciled(master: pd.DataFrame, reconciliation: pd.DataFrame, path=None):
    """Return (reconciled table, loaded_from_existing_file).

    An existing workbook is loaded, never rebuilt: it holds corrections made after the first
    reconciliation (the second review of the other 1,080 reviews).
    """
    path = Path(path) if path else LABELLED_DIR / "kenyan_banking_reviews_annotation_reconciled.xlsx"
    if path.exists():
        reconciled = pd.read_excel(path, sheet_name=RECONCILED_SHEET)
        problems = structural_problems(reconciled, master)
        if problems:
            raise ValueError("The existing reconciled workbook failed structural checks and has not been "
                             "changed: " + "; ".join(problems))
        return reconciled, True

    reconciled = master.copy().set_index("reviewId")
    decisions = reconciliation.set_index("reviewId")
    reconciled.loc[decisions.index, PRIMARY] = decisions["final_primary"]
    reconciled.loc[decisions.index, SECONDARY] = decisions["final_secondary"]
    return reconciled.reset_index(), False


# --------------------------------------------------------------------------- #
# Step 5: verification
# --------------------------------------------------------------------------- #
def verify_reconciled(reconciled: pd.DataFrame, master: pd.DataFrame, reconciliation: pd.DataFrame,
                      loaded: bool, allowed=RECONCILED_CATEGORIES) -> pd.DataFrame:
    """PASS / FAIL table for the reconciled dataset."""
    rows = []

    def add(check, ok, detail=""):
        rows.append({"check": check, "result": "PASS" if ok else "FAIL", "detail": detail})

    add("Record count matches the repaired master", len(reconciled) == len(master), f"{len(reconciled)} vs {len(master)}")
    ids_ok = (not reconciled["reviewId"].isna().any() and not reconciled["reviewId"].duplicated().any()
              and set(reconciled["reviewId"].astype(str)) == set(master["reviewId"].astype(str)))
    add("Review IDs are present, unique and match the master", ids_ok)

    original = [c for c in master.columns if c not in {PRIMARY, SECONDARY, "reviewId"}]
    absent = [c for c in original if c not in reconciled.columns]
    changed = []
    if not absent and ids_ok:
        m = master.assign(reviewId=master["reviewId"].astype(str)).set_index("reviewId").sort_index()
        r = reconciled.assign(reviewId=reconciled["reviewId"].astype(str)).set_index("reviewId").sort_index()
        changed = [c for c in original if not m[c].astype("string").fillna("").equals(r[c].astype("string").fillna(""))]
    add("Original non-annotation fields are unchanged", not absent and not changed,
        f"missing: {absent}" if absent else (f"changed: {changed}" if changed else ""))

    blank = int(reconciled[PRIMARY].isna().sum() + reconciled[PRIMARY].astype(str).str.strip().eq("").sum())
    add("Every review has a primary category", blank == 0, f"{blank} blank")
    bad_primary = sorted(set(reconciled[PRIMARY].dropna()) - set(allowed))
    add("Primary categories are in the approved list", not bad_primary, f"not approved: {bad_primary}" if bad_primary else "")
    bad_secondary = sorted(set(reconciled[SECONDARY].dropna()) - set(allowed))
    add("Secondary categories are in the approved list", not bad_secondary, f"not approved: {bad_secondary}" if bad_secondary else "")
    fees = int((reconciled[PRIMARY] == "FEES_CHARGES").sum() + (reconciled[SECONDARY] == "FEES_CHARGES").sum())
    add("No standalone FEES_CHARGES labels remain", fees == 0, f"{fees} remain")
    unresolved = int((reconciliation["primary_status"] == "UNRESOLVED").sum() + (reconciliation["secondary_status"] == "UNRESOLVED").sum())
    add("No unresolved reconciliation decisions", unresolved == 0, f"{unresolved} unresolved")

    if not loaded:
        mismatches = compare_decisions_with_reconciled(reconciliation, reconciled)
        add("New workbook carries the documented decisions", mismatches.empty, f"{len(mismatches)} mismatches")
    return pd.DataFrame(rows)


def compare_decisions_with_reconciled(reconciliation: pd.DataFrame, reconciled: pd.DataFrame) -> pd.DataFrame:
    """Reviews in the quality sample whose label in the reconciled workbook differs from the decision.

    "Decided" means the agreed label, or the disagreement-log decision where A and B differed.
    For an existing workbook this is a note, not an error: the second review corrected labels
    (for example emoji-only reviews that annotators could not read at first), and any change
    to a quality-sample review should be deliberate.
    """
    decided = reconciliation.assign(
        decided_primary=reconciliation["final_primary"].replace(CATEGORY_MAPPING),
        decided_secondary=reconciliation["final_secondary"].replace(CATEGORY_MAPPING)).set_index("reviewId")
    actual = reconciled.assign(reviewId=reconciled["reviewId"].astype(str)).set_index("reviewId").reindex(decided.index)
    out = pd.DataFrame({
        "decided_primary": decided["decided_primary"], "reconciled_primary": actual[PRIMARY],
        "decided_secondary": decided["decided_secondary"], "reconciled_secondary": actual[SECONDARY]})
    different = ((out["decided_primary"].fillna("") != out["reconciled_primary"].fillna(""))
                 | (out["decided_secondary"].fillna("") != out["reconciled_secondary"].fillna("")))
    return out[different].reset_index()


def label_changes(master: pd.DataFrame, reconciled: pd.DataFrame, qa_ids=()) -> pd.DataFrame:
    """Reviews whose labels differ between the repaired master and the reconciled workbook.

    ``FEES_CHARGES`` merges are not counted as changes. The ``scope`` column separates the
    120 quality-sample reviews (changed by annotator comparison) from the other reviews
    (changed by the second manual review).
    """
    qa_ids = {str(i) for i in qa_ids}
    m = master.assign(reviewId=master["reviewId"].astype(str)).set_index("reviewId")
    r = reconciled.assign(reviewId=reconciled["reviewId"].astype(str)).set_index("reviewId").reindex(m.index)
    before_p, before_s = m[PRIMARY].replace(CATEGORY_MAPPING), m[SECONDARY].replace(CATEGORY_MAPPING)
    out = pd.DataFrame({"primary_before": before_p, "primary_after": r[PRIMARY],
                        "secondary_before": before_s, "secondary_after": r[SECONDARY]})
    out["primary_changed"] = out["primary_before"].fillna("") != out["primary_after"].fillna("")
    out["secondary_changed"] = out["secondary_before"].fillna("") != out["secondary_after"].fillna("")
    out["scope"] = ["quality sample (annotator comparison)" if i in qa_ids else "second review" for i in out.index]
    return out[out["primary_changed"] | out["secondary_changed"]].reset_index()


def transition_table(changes: pd.DataFrame, level: str = "primary") -> pd.DataFrame:
    """Counts of label moves: rows are the old label, columns the new label."""
    before, after = changes[f"{level}_before"].fillna(NO := "NO_SECONDARY_CATEGORY"), changes[f"{level}_after"].fillna(NO)
    moved = changes[f"{level}_changed"]
    return pd.crosstab(before[moved], after[moved], rownames=["before"], colnames=["after"])


# --------------------------------------------------------------------------- #
# Export
# --------------------------------------------------------------------------- #
def tables_equal(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    """Compare two tables by value, ignoring dtype and blank-versus-missing differences."""
    if list(a.columns) != list(b.columns) or len(a) != len(b):
        return False
    x = a.astype("string").fillna("").reset_index(drop=True)
    y = b.astype("string").fillna("").reset_index(drop=True)
    return bool(x.equals(y))


def export_reconciled(reconciled: pd.DataFrame, path, expected_rows: int) -> str:
    """Write the reconciled workbook safely.

    * Missing file: created.
    * Identical content: left untouched (no rewrite, no lost formatting or extra sheets).
    * Different content: written to a temporary file, re-read and checked, then moved into place.
    """
    path = Path(path)
    if len(reconciled) != expected_rows or reconciled["reviewId"].duplicated().any() or reconciled[PRIMARY].isna().any():
        raise ValueError("Cannot export: the reconciled dataset failed its final checks.")
    if path.exists() and tables_equal(pd.read_excel(path, sheet_name=RECONCILED_SHEET), reconciled):
        return f"unchanged: {path.name} already holds exactly these annotations (not rewritten)"
    existed = path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".xlsx", prefix="reconciled_temp_", dir=path.parent, delete=False) as handle:
            temp = Path(handle.name)
        with pd.ExcelWriter(temp, engine="openpyxl") as writer:
            reconciled.to_excel(writer, sheet_name=RECONCILED_SHEET, index=False)
        check = pd.read_excel(temp, sheet_name=RECONCILED_SHEET)
        if len(check) != len(reconciled) or set(check["reviewId"].astype(str)) != set(reconciled["reviewId"].astype(str)):
            raise ValueError("Temporary export does not match the dataset; the existing file was not touched.")
        os.replace(temp, path)
        temp = None
    finally:
        if temp is not None and temp.exists():
            temp.unlink()
    return f"{'updated' if existed else 'created'}: {path.name} ({len(reconciled)} records)"


def build_report_tables(reconciled, reconciliation, comparison, merge_counts, loaded, changes=None) -> dict:
    """The sheets of the reconciliation report."""
    metrics = [
        ("Total reviews", len(reconciled)),
        ("QA reviews reconciled", len(reconciliation)),
        ("Primary annotator agreements", int((reconciliation["primary_status"] == "Annotators agreed").sum())),
        ("Primary group resolutions", int((reconciliation["primary_status"] == "Group resolution").sum())),
        ("Secondary annotator agreements", int((reconciliation["secondary_status"] == "Annotators agreed").sum())),
        ("Secondary group resolutions", int(reconciliation["secondary_status"].str.startswith("Group resolution").sum())),
        ("Primary FEES_CHARGES labels merged", merge_counts["primary"]),
        ("Secondary FEES_CHARGES labels merged", merge_counts["secondary"]),
        ("Existing reconciled workbook loaded", loaded),
    ]
    if changes is not None:
        metrics += [("Primary labels changed since the repaired master", int(changes["primary_changed"].sum())),
                    ("Secondary labels changed since the repaired master", int(changes["secondary_changed"].sum()))]
    secondary = comparison[~comparison["secondary_A_equals_B"]].copy()
    secondary["difference_type"] = secondary.apply(secondary_difference_type, axis=1)
    return {"summary": pd.DataFrame(metrics, columns=["Metric", "Value"]),
            "reconciliation_details": reconciliation,
            "secondary_differences": secondary}


def write_report(tables: dict, path=REPORT_XLSX, refresh: bool = False) -> str:
    """Write the report if it is missing, or when ``refresh`` is requested."""
    path = Path(path)
    if path.exists() and not refresh:
        return f"report already exists (use --refresh-report to regenerate): {path.name}"
    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for name, table in tables.items():
            table.to_excel(writer, sheet_name=name, index=False)
    return f"{'regenerated' if refresh else 'created'}: {path.name}"

"""Targeted annotation rounds that expand the MODELLING dataset only.

The reconciled 1,200-review workbook is frozen: EDA reads it, and nothing here
writes to it. New labels are appended to a separate expansion workbook, and
``src.modelling.data.load_modelling_dataset`` combines the two at load time.

Workflow for one round (see ``run_annotation_expansion.py``):

1. ``select_round``     - pick unlabelled reviews likely to belong to weak
                          classes and write two annotator workbooks.
2. ``build_reconciliation`` - compare the two workbooks, report agreement on
                          the overlap rows and write a reconciliation sheet.
3. ``merge_round``      - append the reconciled labels to the expansion workbook.
"""

import re

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from src.config import (
    CATEGORIES,
    EXPANSION_DIR,
    MODELLING_EXPANSION_XLSX,
    PROCESSED_CSV,
    RANDOM_STATE,
    SHORT_REVIEW_WORDS,
)
from src.modelling.data import load_reconciled_dataset
from src.modelling.splits import normalise_review_text


# Classes the current model handles worst; model-targeted picks go here.
TARGET_CLASSES = [
    "CUSTOMER_SUPPORT",
    "TRANSACTION_ISSUES",
    "SERVICE_LIMITATIONS",
    "OTHER / UNCLEAR",
]

# English / Kiswahili / Sheng seed terms. FEES_CHARGES has no labelled
# examples, so keywords are the only way to surface candidates for it.
KEYWORD_GROUPS = {
    "FEES_CHARGES": [
        r"charg\w*", r"fees?", r"cost\w*", r"expensive", r"ushuru",
        r"makato", r"excise", r"commission", r"maintenance fee",
    ],
    "TRANSACTION_ISSUES": [
        r"pending", r"revers\w*", r"deduct\w*", r"not received",
        r"imekatwa", r"paybill", r"till", r"m-?pesa", r"refund\w*",
        r"failed transaction", r"pesa yangu",
    ],
    "CUSTOMER_SUPPORT": [
        r"customer (?:care|service|support)", r"call cent\w*", r"branch",
        r"no (?:one|response|reply)", r"helpline", r"agent", r"email(?:ed)?",
    ],
    "SERVICE_LIMITATIONS": [
        r"limit\w*", r"loan\w*", r"statement", r"overdraft",
        r"not available", r"no option", r"feature", r"blocked", r"frozen account",
    ],
}

ANNOTATOR_COLUMNS = [
    "reviewId", "app_name", "at", "score", "content",
    "primary_category", "secondary_category",
    "text_suitability", "annotation_notes",
]


# --------------------------------------------------------------------------- #
# Paths
# --------------------------------------------------------------------------- #
def round_paths(round_number):
    tag = f"round_{round_number:02d}"
    return {
        "selection_log": EXPANSION_DIR / f"{tag}_selection_log.csv",
        "annotator_A": EXPANSION_DIR / f"{tag}_annotator_A.xlsx",
        "annotator_B": EXPANSION_DIR / f"{tag}_annotator_B.xlsx",
        "reconciliation": EXPANSION_DIR / f"{tag}_reconciliation.xlsx",
    }


def load_expansion_labels():
    """Return the expansion workbook, or an empty frame if no round merged yet."""
    if not MODELLING_EXPANSION_XLSX.exists():
        return pd.DataFrame(columns=[
            "reviewId", "app_name", "at", "score", "content",
            "primary_category", "secondary_category",
            "annotation_round", "sampling_method",
        ])
    data = pd.read_excel(MODELLING_EXPANSION_XLSX)
    data["reviewId"] = data["reviewId"].astype(str).str.strip()
    return data


# --------------------------------------------------------------------------- #
# Step 1: candidate selection
# --------------------------------------------------------------------------- #
def build_unlabelled_pool():
    """Processed reviews not yet labelled anywhere, deduplicated by text.

    Any review whose normalised text matches a reconciled or expansion review
    is excluded, so copies of test-set reviews can never enter training.
    """
    processed = pd.read_csv(PROCESSED_CSV)
    processed["reviewId"] = processed["reviewId"].astype(str).str.strip()

    reconciled = load_reconciled_dataset()
    expansion = load_expansion_labels()
    labelled = pd.concat(
        [reconciled[["reviewId", "content"]], expansion[["reviewId", "content"]]],
        ignore_index=True,
    )

    processed["_norm"] = normalise_review_text(processed)
    labelled_norm = set(normalise_review_text(labelled))

    pool = processed[
        ~processed["reviewId"].isin(set(labelled["reviewId"]))
        & ~processed["_norm"].isin(labelled_norm)
        & processed["content"].fillna("").str.strip().ne("")
    ].drop_duplicates("_norm")

    # Short 4-5 star praise is already plentiful (POSITIVE_EXPERIENCE, F1 0.94).
    word_count = pool["content"].fillna("").str.split().str.len()
    pool = pool[~((pool["score"] >= 4) & (word_count < SHORT_REVIEW_WORDS))]

    return pool.drop(columns="_norm").reset_index(drop=True)


def _score_pool(pool):
    """Fit the embedding classifier on labelled DEVELOPMENT data and score the pool.

    The reconciled test split is never used for fitting, so the test set stays
    untouched by the selection process.
    """
    from sentence_transformers import SentenceTransformer

    from src.modelling.data import load_modelling_dataset
    from src.modelling.embedding_model import (
        EMBEDDING_MODEL_NAME,
        build_embedding_classifier,
        encode_reviews,
    )

    development, _ = load_modelling_dataset()
    encoder = SentenceTransformer(EMBEDDING_MODEL_NAME)

    classifier = build_embedding_classifier()
    classifier.fit(
        encode_reviews(development["content"], model=encoder),
        development["primary_category"],
    )
    probabilities = classifier.predict_proba(
        encode_reviews(pool["content"], model=encoder)
    )
    return pd.DataFrame(probabilities, columns=classifier.classes_, index=pool.index)


def _keyword_hits(pool):
    text = pool["content"].fillna("").str.lower()
    hits = pd.DataFrame(index=pool.index)
    for group, patterns in KEYWORD_GROUPS.items():
        regex = r"\b(" + "|".join(patterns) + r")\b"
        hits[group] = text.str.contains(regex, regex=True, flags=re.IGNORECASE)
    return hits


def select_round(round_number, batch_size=400, overlap_fraction=0.10,
                 random_state=RANDOM_STATE):
    """Select a targeted batch and write the two annotator workbooks.

    Budget split: 50% model-targeted (top probability per weak class),
    25% keyword seeds (FEES_CHARGES first), 25% most uncertain predictions.
    """
    paths = round_paths(round_number)
    if paths["annotator_A"].exists() or paths["annotator_B"].exists():
        raise FileExistsError(
            f"Round {round_number} workbooks already exist; refusing to overwrite."
        )
    EXPANSION_DIR.mkdir(parents=True, exist_ok=True)

    pool = build_unlabelled_pool()
    print(f"Unlabelled candidate pool: {len(pool)} reviews")

    probabilities = _score_pool(pool)
    keywords = _keyword_hits(pool)
    rng = np.random.default_rng(random_state)

    chosen = {}  # index -> sampling_method

    def take(indices, method, limit):
        added = 0
        for idx in indices:
            if added >= limit:
                break
            if idx not in chosen:
                chosen[idx] = method
                added += 1

    # 1. Model-targeted
    per_class = int(batch_size * 0.50) // len(TARGET_CLASSES)
    for label in TARGET_CLASSES:
        if label in probabilities:
            ranked = probabilities[label].sort_values(ascending=False).index
            take(ranked, f"model_top:{label}", per_class)

    # 2. Keyword seeds, FEES_CHARGES given half of the keyword budget
    keyword_budget = int(batch_size * 0.25)
    fee_budget = keyword_budget // 2
    other_groups = [g for g in KEYWORD_GROUPS if g != "FEES_CHARGES"]
    budgets = {"FEES_CHARGES": fee_budget}
    for group in other_groups:
        budgets[group] = (keyword_budget - fee_budget) // len(other_groups)
    for group, limit in budgets.items():
        candidates = keywords.index[keywords[group]].to_numpy()
        take(rng.permutation(candidates), f"keyword:{group}", limit)

    # 3. Uncertainty: smallest gap between the top two class probabilities
    sorted_probs = np.sort(probabilities.to_numpy(), axis=1)
    margin = pd.Series(sorted_probs[:, -1] - sorted_probs[:, -2], index=pool.index)
    take(margin.sort_values().index, "uncertainty", batch_size - len(chosen))

    batch = pool.loc[list(chosen)].copy()
    batch["sampling_method"] = [chosen[i] for i in batch.index]
    batch["model_top_prediction"] = probabilities.loc[batch.index].idxmax(axis=1)
    batch["model_top_probability"] = probabilities.loc[batch.index].max(axis=1)

    # Shuffle so annotators cannot infer the selection method from row order.
    batch = batch.sample(frac=1, random_state=random_state).reset_index(drop=True)

    n_overlap = int(round(len(batch) * overlap_fraction))
    batch["assigned_to"] = "A"
    batch.loc[: n_overlap - 1, "assigned_to"] = "BOTH"
    rest = batch.index[n_overlap:]
    batch.loc[rest[len(rest) // 2:], "assigned_to"] = "B"

    # Selection log keeps model scores for traceability; annotators never see it.
    batch[[
        "reviewId", "app_name", "score", "sampling_method", "assigned_to",
        "model_top_prediction", "model_top_probability",
    ]].to_csv(paths["selection_log"], index=False)

    for annotator in ["A", "B"]:
        rows = batch[batch["assigned_to"].isin([annotator, "BOTH"])].copy()
        for column in ANNOTATOR_COLUMNS:
            if column not in rows:
                rows[column] = ""
        _write_annotator_workbook(rows[ANNOTATOR_COLUMNS],
                                  paths[f"annotator_{annotator}"])

    print("\nSelection summary:")
    print(batch["sampling_method"].value_counts().to_string())
    print(f"\nOverlap rows (both annotators): {n_overlap}")
    print(f"Annotator A rows: {(batch['assigned_to'] != 'B').sum()}")
    print(f"Annotator B rows: {(batch['assigned_to'] != 'A').sum()}")
    for key, path in paths.items():
        if key != "reconciliation":
            print(f"Wrote {path}")
    return batch


def _write_annotator_workbook(rows, path):
    """Write a workbook with category drop-downs on the label columns."""
    from openpyxl.worksheet.datavalidation import DataValidation

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        rows.to_excel(writer, index=False, sheet_name="annotation")
        pd.DataFrame({"category": CATEGORIES}).to_excel(
            writer, index=False, sheet_name="categories"
        )
        sheet = writer.sheets["annotation"]
        last_row = len(rows) + 1
        validation = DataValidation(
            type="list",
            formula1=f"=categories!$A$2:$A${len(CATEGORIES) + 1}",
            allow_blank=True,
        )
        sheet.add_data_validation(validation)
        for column in ["primary_category", "secondary_category"]:
            letter = chr(ord("A") + ANNOTATOR_COLUMNS.index(column))
            validation.add(f"{letter}2:{letter}{last_row}")
        sheet.column_dimensions["E"].width = 80


# --------------------------------------------------------------------------- #
# Step 2: agreement and reconciliation sheet
# --------------------------------------------------------------------------- #
def _read_annotator(path):
    data = pd.read_excel(path, sheet_name="annotation")
    data["reviewId"] = data["reviewId"].astype(str).str.strip()
    for column in ["primary_category", "secondary_category"]:
        data[column] = data[column].fillna("").astype(str).str.strip()
    missing = data["primary_category"].eq("")
    if missing.any():
        raise ValueError(f"{path.name}: {missing.sum()} rows have no primary_category.")
    invalid = set(data["primary_category"]) - set(CATEGORIES)
    if invalid:
        raise ValueError(f"{path.name}: unapproved categories {sorted(invalid)}")
    return data


def build_reconciliation(round_number):
    """Report overlap agreement and write a sheet with a `final_category` column.

    Agreed and single-annotator rows are pre-filled; disagreements are left
    blank for the team to decide.
    """
    paths = round_paths(round_number)
    if paths["reconciliation"].exists():
        raise FileExistsError(f"{paths['reconciliation']} already exists.")

    a = _read_annotator(paths["annotator_A"])
    b = _read_annotator(paths["annotator_B"])
    log = pd.read_csv(paths["selection_log"], dtype={"reviewId": str})

    overlap = a.merge(b[["reviewId", "primary_category", "secondary_category"]],
                      on="reviewId", suffixes=("_A", "_B"))
    if len(overlap):
        agreement = (overlap["primary_category_A"] == overlap["primary_category_B"]).mean()
        kappa = cohen_kappa_score(overlap["primary_category_A"], overlap["primary_category_B"])
        print(f"Overlap rows: {len(overlap)}")
        print(f"Primary agreement: {agreement:.1%}   Cohen's kappa: {kappa:.3f}")

    only_a = a[~a["reviewId"].isin(overlap["reviewId"])].copy()
    only_b = b[~b["reviewId"].isin(overlap["reviewId"])].copy()
    for frame, who in [(only_a, "A"), (only_b, "B")]:
        frame["annotated_by"] = who
        frame["final_category"] = frame["primary_category"]
        frame["final_secondary"] = frame["secondary_category"]

    overlap["annotated_by"] = "BOTH"
    agree = overlap["primary_category_A"] == overlap["primary_category_B"]
    overlap["final_category"] = np.where(agree, overlap["primary_category_A"], "")
    overlap["final_secondary"] = np.where(agree, overlap["secondary_category_A"], "")

    sheet = pd.concat([overlap, only_a, only_b], ignore_index=True)
    sheet = sheet.merge(log[["reviewId", "sampling_method"]], on="reviewId", how="left")
    sheet.to_excel(paths["reconciliation"], index=False)

    print(f"Disagreements to resolve (blank final_category): {(~agree).sum()}")
    print(f"Wrote {paths['reconciliation']}")
    return sheet


# --------------------------------------------------------------------------- #
# Step 3: append to the expansion workbook
# --------------------------------------------------------------------------- #
def merge_round(round_number):
    """Append a fully reconciled round to the modelling expansion workbook."""
    paths = round_paths(round_number)
    sheet = pd.read_excel(paths["reconciliation"])
    sheet["reviewId"] = sheet["reviewId"].astype(str).str.strip()
    sheet["final_category"] = sheet["final_category"].fillna("").astype(str).str.strip()

    if sheet["final_category"].eq("").any():
        raise ValueError(
            f"{sheet['final_category'].eq('').sum()} rows still have no final_category."
        )
    invalid = set(sheet["final_category"]) - set(CATEGORIES)
    if invalid:
        raise ValueError(f"Unapproved categories: {sorted(invalid)}")

    existing = load_expansion_labels()
    if "annotation_round" in existing and (existing["annotation_round"] == round_number).any():
        raise ValueError(f"Round {round_number} is already merged.")
    if sheet["reviewId"].isin(set(existing["reviewId"])).any():
        raise ValueError("Some reviews in this round are already in the expansion set.")

    new_rows = pd.DataFrame({
        "reviewId": sheet["reviewId"],
        "app_name": sheet["app_name"],
        "at": sheet["at"],
        "score": sheet["score"],
        "content": sheet["content"],
        "primary_category": sheet["final_category"],
        "secondary_category": sheet["final_secondary"].replace("", np.nan),
        "annotation_round": round_number,
        "sampling_method": sheet["sampling_method"],
    })
    combined = pd.concat([existing, new_rows], ignore_index=True)
    combined.to_excel(MODELLING_EXPANSION_XLSX, index=False)

    print(f"Appended {len(new_rows)} reviews from round {round_number}.")
    print(f"Expansion workbook now has {len(combined)} reviews:")
    print(combined["primary_category"].value_counts().to_string())
    return combined

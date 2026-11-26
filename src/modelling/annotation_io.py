"""Turn an annotation batch into Excel files for annotators, and read the finished files back.

Annotators get only what they need: a running number, the review, its app, date and rating,
and two label columns with drop-down lists. The model's guesses and the reason a review was
picked are never in these files (they stay in the selection log), so they cannot influence the
labels.

Reading back checks every returned file before anything reaches the model: each review is
present once, every primary category is one of the approved seven, secondary categories are
valid and different from the primary, and no review is already in the reconciled 1,200.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from src.config import NO_SECONDARY, RECONCILED_CATEGORIES

COLUMNS = ["No.", "reviewId", "app_name", "at", "score", "content", "primary_category", "secondary_category"]
WIDTHS = {"No.": 6, "reviewId": 38, "app_name": 15, "at": 19, "score": 7, "content": 80,
          "primary_category": 26, "secondary_category": 26}
LISTS_SHEET = "Lists"


def split_parts(batch: pd.DataFrame, parts: int) -> list[pd.DataFrame]:
    """Cut the batch into ``parts`` consecutive pieces of nearly equal size."""
    parts = max(1, min(parts, len(batch)))
    size, extra = divmod(len(batch), parts)
    out, start = [], 0
    for k in range(parts):
        end = start + size + (1 if k < extra else 0)
        out.append(batch.iloc[start:end].copy())
        start = end
    return out


def build_workbook(part: pd.DataFrame, path: Path, first_number: int = 1) -> Path:
    """Write one annotator workbook with drop-down lists for both label columns."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Annotate"

    ws.append(COLUMNS)
    for header in ws[1]:
        header.font = Font(bold=True, color="FFFFFF")
        header.fill = PatternFill("solid", fgColor="305496")
        header.alignment = Alignment(vertical="center")
    for column, name in enumerate(COLUMNS, start=1):
        ws.column_dimensions[ws.cell(row=1, column=column).column_letter].width = WIDTHS[name]

    for number, (_, row) in enumerate(part.iterrows(), start=first_number):
        ws.append([number, row["reviewId"], row["app_name"], str(row["at"]), row["score"], row["content"], None, None])
    for row in ws.iter_rows(min_row=2):
        row[5].alignment = Alignment(wrap_text=True, vertical="top")
        for cell in (row[0], row[1], row[2], row[3], row[4]):
            cell.alignment = Alignment(vertical="top")
    ws.freeze_panes = "A2"

    # Category lists live on a hidden sheet so entries such as "OTHER / UNCLEAR" stay intact.
    lists = wb.create_sheet(LISTS_SHEET)
    for i, label in enumerate(RECONCILED_CATEGORIES, start=1):
        lists.cell(row=i, column=1, value=label)
    for i, label in enumerate([NO_SECONDARY] + RECONCILED_CATEGORIES, start=1):
        lists.cell(row=i, column=2, value=label)
    lists.sheet_state = "hidden"

    last = max(ws.max_row, 2)
    primary = DataValidation(type="list", formula1=f"={LISTS_SHEET}!$A$1:$A${len(RECONCILED_CATEGORIES)}",
                             allow_blank=True, showErrorMessage=True,
                             errorTitle="Not a category", error="Pick a category from the list.")
    secondary = DataValidation(type="list", formula1=f"={LISTS_SHEET}!$B$1:$B${len(RECONCILED_CATEGORIES) + 1}",
                               allow_blank=True, showErrorMessage=True,
                               errorTitle="Not a category", error="Pick a category from the list.")
    ws.add_data_validation(primary)
    ws.add_data_validation(secondary)
    primary.add(f"G2:G{last}")
    secondary.add(f"H2:H{last}")

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)
    return path


def read_completed(paths) -> pd.DataFrame:
    """Read finished workbooks into one table (reviewId and the two label columns)."""
    frames = []
    for path in paths:
        ws = load_workbook(path, read_only=True, data_only=True)["Annotate"]
        rows = list(ws.iter_rows(values_only=True))
        header = list(rows[0])
        missing = [c for c in COLUMNS if c not in header]
        if missing:
            raise ValueError(f"{Path(path).name} is missing columns {missing}; was the header changed?")
        frame = pd.DataFrame(rows[1:], columns=header)
        frame["source_file"] = Path(path).name
        frames.append(frame.dropna(subset=["reviewId"]))
    return pd.concat(frames, ignore_index=True)


def validate_completed(completed: pd.DataFrame, batch: pd.DataFrame, reconciled_ids,
                       allow_partial: bool = False) -> list[str]:
    """Return a list of problems (empty means the labels can be used)."""
    problems: list[str] = []
    done = completed.copy()
    for col in ("primary_category", "secondary_category"):
        done[col] = done[col].astype("string").str.strip()

    dup = done["reviewId"][done["reviewId"].duplicated()].tolist()
    if dup:
        problems.append(f"{len(dup)} review(s) appear more than once, e.g. {dup[:3]}")
    unknown = sorted(set(done["reviewId"]) - set(batch["reviewId"]))
    if unknown:
        problems.append(f"{len(unknown)} review(s) are not in the batch, e.g. {unknown[:3]}")
    overlap = sorted(set(done["reviewId"]) & set(reconciled_ids))
    if overlap:
        problems.append(f"{len(overlap)} review(s) are already in the reconciled 1,200, e.g. {overlap[:3]}")

    blank = done["primary_category"].isna() | (done["primary_category"] == "")
    if blank.any():
        text = f"{int(blank.sum())} review(s) have no primary category, e.g. No. {done.loc[blank, 'No.'].head(5).tolist()}"
        if not allow_partial:
            problems.append(text)
    bad_primary = done.loc[~blank & ~done["primary_category"].isin(RECONCILED_CATEGORIES), "primary_category"]
    if len(bad_primary):
        problems.append(f"Unapproved primary categories: {sorted(set(bad_primary))}")

    secondary = done["secondary_category"].fillna("")
    allowed = set(RECONCILED_CATEGORIES) | {NO_SECONDARY, ""}
    bad_secondary = secondary[~secondary.isin(allowed)]
    if len(bad_secondary):
        problems.append(f"Unapproved secondary categories: {sorted(set(bad_secondary))}")
    same = (~blank) & (secondary == done["primary_category"])
    if same.any():
        problems.append(f"{int(same.sum())} review(s) have the same primary and secondary category")

    missing = set(batch["reviewId"]) - set(done["reviewId"])
    if missing and not allow_partial:
        problems.append(f"{len(missing)} review(s) from the batch were not returned")
    return problems


def finalise(completed: pd.DataFrame, batch: pd.DataFrame) -> pd.DataFrame:
    """Labelled batch ready for modelling: the batch details plus the annotators' labels."""
    labels = completed[["reviewId", "primary_category", "secondary_category"]].copy()
    labels["primary_category"] = labels["primary_category"].astype("string").str.strip()
    labels["secondary_category"] = (labels["secondary_category"].astype("string").str.strip()
                                    .replace("", pd.NA).fillna(NO_SECONDARY))
    labels = labels[labels["primary_category"].notna() & (labels["primary_category"] != "")]
    details = batch[["reviewId", "app_name", "at", "score", "content"]]
    return details.merge(labels, on="reviewId", how="inner", validate="one_to_one")

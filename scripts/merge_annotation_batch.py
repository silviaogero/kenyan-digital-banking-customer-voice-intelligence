"""Check a finished annotation batch and add it to the MODELLING expansion workbook.

    python -m scripts.merge_annotation_batch --batch 2            # check only (nothing is written)
    python -m scripts.merge_annotation_batch --batch 2 --write    # check, then append

Reads data/labelled/annotation_batch_N_completed*.xlsx and compares it with
data/labelled/next_annotation_batch_N.csv. The reconciled 1,200 workbook is never changed.
Labels are appended to the expansion workbook as round N (batch 2 = round 2, batch 3 = round 3),
in the same layout src.modelling.expansion uses, so load_modelling_dataset() picks them up.
"""

import argparse
import sys

import numpy as np
import pandas as pd

from src.config import ANNOTATION_RECONCILED_XLSX, LABELLED_DIR, MODELLING_EXPANSION_XLSX, NO_SECONDARY
from src.modelling.annotation_io import finalise, read_completed, validate_completed
from src.modelling.expansion import load_expansion_labels


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--batch", type=int, required=True, help="batch number, e.g. 2 or 3")
    parser.add_argument("--write", action="store_true", help="append to the expansion workbook")
    args = parser.parse_args()

    files = sorted(LABELLED_DIR.glob(f"annotation_batch_{args.batch}_completed*.xlsx"))
    batch_csv = LABELLED_DIR / f"next_annotation_batch_{args.batch}.csv"
    if not files:
        sys.exit(f"No files named annotation_batch_{args.batch}_completed*.xlsx in {LABELLED_DIR}")
    batch = pd.read_csv(batch_csv, encoding="utf-8-sig")
    reconciled_ids = pd.read_excel(ANNOTATION_RECONCILED_XLSX)["reviewId"].astype(str)

    completed = read_completed(files)
    problems = validate_completed(completed, batch, reconciled_ids)
    existing = load_expansion_labels()
    if (existing.get("annotation_round") == args.batch).any():
        problems.append(f"Round {args.batch} is already in the expansion workbook.")
    if completed["reviewId"].astype(str).isin(set(existing["reviewId"])).any():
        problems.append("Some reviews are already in the expansion workbook.")
    if problems:
        print("Problems found, nothing written:")
        for problem in problems:
            print(" -", problem)
        sys.exit(1)

    labelled = finalise(completed, batch)
    secondary = labelled["secondary_category"].replace(NO_SECONDARY, np.nan)
    new_rows = pd.DataFrame({
        "reviewId": labelled["reviewId"], "app_name": labelled["app_name"], "at": labelled["at"],
        "score": labelled["score"], "content": labelled["content"],
        "primary_category": labelled["primary_category"], "secondary_category": secondary,
        "annotation_round": args.batch, "sampling_method": f"targeted_batch_{args.batch}",
    })
    print(f"{len(files)} file(s) OK: {len(new_rows)} reviews for round {args.batch}")
    print(new_rows["primary_category"].value_counts().to_string())

    if not args.write:
        print("Check only. Add --write to append to the expansion workbook.")
        return
    combined = pd.concat([existing, new_rows], ignore_index=True)
    combined.to_excel(MODELLING_EXPANSION_XLSX, index=False)
    print(f"Expansion workbook now has {len(combined)} reviews: {MODELLING_EXPANSION_XLSX.name}")


if __name__ == "__main__":
    main()

"""Create Excel annotation files from the batch 2 CSV.

    python -m scripts.make_annotation_workbook            # one file
    python -m scripts.make_annotation_workbook --parts 4  # one file per annotator

Writes data/labelled/annotation_batch_2_for_annotators_part1.xlsx (and _part2, ...). Each
file lists the reviews in order, with drop-down lists for the primary and secondary
category. Annotators work from the top to the bottom, then send the file back unchanged
apart from the primary_category and secondary_category columns.
"""

import argparse

import pandas as pd

from src.config import LABELLED_DIR
from src.modelling.annotation_io import build_workbook, split_parts

BATCH_CSV = LABELLED_DIR / "next_annotation_batch_2.csv"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--parts", type=int, default=1, help="number of annotators to split the batch between")
    args = parser.parse_args()

    if not BATCH_CSV.exists():
        raise FileNotFoundError(f"{BATCH_CSV} not found. Run: python -m scripts.suggest_annotation_batch_2")
    batch = pd.read_csv(BATCH_CSV, encoding="utf-8-sig")

    start = 1
    for k, part in enumerate(split_parts(batch, args.parts), start=1):
        path = LABELLED_DIR / f"annotation_batch_2_for_annotators_part{k}.xlsx"
        build_workbook(part, path, first_number=start)
        print(f"Part {k}: {len(part)} reviews (No. {start} to {start + len(part) - 1}) -> {path.name}")
        start += len(part)


if __name__ == "__main__":
    main()

"""Draw (or re-check) the annotation samples.

    python -m scripts.prepare_annotation_samples --check   # redraw and compare with saved files (default)
    python -m scripts.prepare_annotation_samples --create  # create any sample file that is missing

Existing files are never overwritten: they hold work done by people. --check redraws the
samples from the current data with the fixed seed and reports whether they match the saved files.
"""

import argparse
import sys

import pandas as pd

from src.annotation import sampling as s
from src.config import (ANNOTATION_REPAIRED_XLSX, ANNOTATION_SAMPLE_CSV, LABELLED_DIR,
                        PROCESSED_CSV, QA_ANNOTATOR_A_XLSX, QA_ANNOTATOR_B_XLSX)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--create", action="store_true", help="create sample files that do not exist yet")
    args = parser.parse_args()
    ok = True

    reviews = pd.read_csv(PROCESSED_CSV)
    sample = s.draw_sample(reviews, s.SAMPLE_PER_APP)
    print(f"Drew {len(sample)} reviews ({s.SAMPLE_PER_APP} per app) from {len(reviews):,} processed reviews.")
    if ANNOTATION_SAMPLE_CSV.exists():
        r = s.reproduces(sample, pd.read_csv(ANNOTATION_SAMPLE_CSV)["reviewId"])
        print("1,200 sample vs saved file:", r)
        ok &= r["same_reviews"]
    if args.create:
        print(s.write_if_missing(s.annotation_sample_table(sample), ANNOTATION_SAMPLE_CSV))

    if ANNOTATION_REPAIRED_XLSX.exists():
        master = pd.read_excel(ANNOTATION_REPAIRED_XLSX)
        qa = s.draw_sample(master, s.QA_SAMPLE_PER_APP)
        print(f"Drew {len(qa)} quality-sample reviews ({s.QA_SAMPLE_PER_APP} per app) from the repaired master.")
        if QA_ANNOTATOR_A_XLSX.exists():
            r = s.reproduces(qa, pd.read_excel(QA_ANNOTATOR_A_XLSX)["reviewId"])
            print("Quality sample vs annotator A file:", r)
            ok &= r["same_reviews"]
        if args.create:
            template = s.annotator_template(qa)
            for path in (QA_ANNOTATOR_A_XLSX, QA_ANNOTATOR_B_XLSX):
                print(s.write_if_missing(template, path))
    else:
        print("Repaired master not found; quality sample skipped.")
    print("\nREPRODUCIBLE" if ok else "\nMISMATCH: the saved files differ from a fresh draw.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

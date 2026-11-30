"""Validate the raw and processed review data.

    python -m scripts.validate_data                  # raw (if present) and processed
    python -m scripts.validate_data --processed-only

The raw file holds reviewer names and is private, so it is not in the repository. If it is not
on this computer, the raw checks are skipped and only the processed data is checked.
Exits with status 1 if any check fails; warnings do not change the exit status.
"""

import argparse
import sys

import pandas as pd

from src.config import PROCESSED_CSV, RAW_CSV
from src.data import validation as v


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--processed-only", action="store_true", help="skip the raw-data checks")
    args = parser.parse_args()
    failed = False

    raw = None
    if not args.processed_only:
        if RAW_CSV.exists():
            raw = pd.read_csv(RAW_CSV, encoding="utf-8-sig")
            print(f"RAW DATA ({len(raw):,} rows)")
            table = v.check_raw(raw)
            print(table.to_string(index=False))
            failed |= not v.failures(table).empty
        else:
            print(f"Raw file not found, raw checks skipped: {RAW_CSV}")

    if not PROCESSED_CSV.exists():
        print(f"\nProcessed file not found: {PROCESSED_CSV}\nRun: python -m src.preprocessing.clean")
        return 1
    processed = pd.read_csv(PROCESSED_CSV, encoding="utf-8-sig")
    print(f"\nPROCESSED DATA ({len(processed):,} rows)")
    table = v.check_processed(processed, raw)
    print(table.to_string(index=False))
    failed |= not v.failures(table).empty

    print("\nVALIDATION FAILED" if failed else "\nVALIDATION PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

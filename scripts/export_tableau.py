"""Regenerate the six Tableau-ready CSV files for EDA questions 1, 2 and 3.

Run from the project root:
    python -m scripts.export_tableau
    python -m scripts.export_tableau --output-dir /tmp/tableau_check   (does not touch data/processed)

All logic lives in ``src/analysis``; this script only loads, calls, validates and saves.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.analysis.eda_prep import (
    load_processed_reviews,
    load_reconciled_annotations,
    validate_inputs,
)
from src.analysis.tableau_exports import (  # noqa: F401  (re-exported for existing callers)
    EXPECTED_SCHEMAS,
    build_all_exports,
    save_exports,
    validate_exports,
)
from src.config import ANNOTATION_RECONCILED_XLSX, PROCESSED_CSV, PROCESSED_DIR


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output-dir", type=Path, default=PROCESSED_DIR,
                        help="where to write the CSVs (default: data/processed)")
    args = parser.parse_args(argv)

    print("\n" + "=" * 65)
    print("KENYAN DIGITAL BANKING CUSTOMER VOICE INTELLIGENCE - TABLEAU DATA EXPORT")
    print("=" * 65)
    try:
        for path in (PROCESSED_CSV, ANNOTATION_RECONCILED_XLSX):
            if not path.exists():
                raise FileNotFoundError(f"Required input file not found: {path}")
        df = load_processed_reviews()
        df_annot = load_reconciled_annotations()
        validate_inputs(df, df_annot)
        print(f"Processed reviews loaded: {len(df):,}")
        print(f"Reconciled annotations loaded: {len(df_annot):,}")

        exports = build_all_exports(df, df_annot)
        validate_exports(exports)
        for name, table in exports.items():
            print(f"VALIDATED: {name} ({table.shape[0]:,} rows, {table.shape[1]} columns)")
        save_exports(exports, args.output_dir)
        print(f"\nExported {len(exports)} files to {args.output_dir}")
    except (FileNotFoundError, ValueError, TypeError, KeyError) as error:
        print(f"\nTABLEAU EXPORT FAILED\nReason: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

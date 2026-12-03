"""Build the structured KBA survey tables and their data dictionary.

Run from the project root:
    python -m scripts.build_kba_dataset
    python -m scripts.build_kba_dataset --output-dir /tmp/kba_check   (does not touch data/processed)

The values are held in ``src/kba/extracted_values.py``; the KBA PDF in data/raw is never modified.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from src.config import PROCESSED_DIR
from src.kba import analysis, extract
from src.kba.dictionary import build_dictionary


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output-dir", type=Path, default=PROCESSED_DIR,
                        help="where to write the CSVs (default: data/processed)")
    args = parser.parse_args(argv)
    try:
        tables = extract.build_all()
        for name, table in tables.items():
            print(f"BUILT: {name} ({table.shape[0]:,} rows, {table.shape[1]} columns)")
        sums = analysis.percentage_sum_check(tables["kba_chart_data"])
        flagged = sums[sums["status"] == "check"]
        print(f"Chart-years checked: {len(sums)}; not summing to about 100: {len(flagged)}")
        for _, row in flagged.iterrows():
            print(f"  CHECK: {row['chart_name']} {row['year']} totals {row['total']}")
        paths = extract.save_tables(tables, args.output_dir)
        dictionary = build_dictionary(tables)
        dictionary_path = Path(args.output_dir) / "kba_data_dictionary.csv"
        dictionary.to_csv(dictionary_path, index=False, encoding="utf-8")
        print(f"\nWrote {len(paths) + 1} files to {args.output_dir}")
    except (ValueError, KeyError, OSError) as error:
        print(f"\nKBA DATASET BUILD FAILED\nReason: {error}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

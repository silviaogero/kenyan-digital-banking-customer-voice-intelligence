"""Reconcile annotator labels into the final labelled dataset.

    python -m scripts.reconcile_annotations                  # check everything, export only if needed
    python -m scripts.reconcile_annotations --refresh-report # also regenerate the Excel report

Never overwrites annotator workbooks or disagreement logs. The reconciled workbook is only
rewritten if its content changes. Exits with status 1 if any check fails.
"""

import argparse
import sys

import pandas as pd

from src.annotation import reconciliation as r
from src.config import (ANNOTATION_RECONCILED_XLSX, ANNOTATION_REPAIRED_XLSX, PRIMARY_DISAGREEMENT_LOG,
                        QA_ANNOTATOR_A_XLSX, QA_ANNOTATOR_B_XLSX, SECONDARY_DISAGREEMENT_LOG)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--refresh-report", action="store_true", help="regenerate the reconciliation report")
    args = parser.parse_args()

    master = pd.read_excel(ANNOTATION_REPAIRED_XLSX)
    a, b = pd.read_excel(QA_ANNOTATOR_A_XLSX), pd.read_excel(QA_ANNOTATOR_B_XLSX)
    plog, slog = pd.read_excel(PRIMARY_DISAGREEMENT_LOG), pd.read_excel(SECONDARY_DISAGREEMENT_LOG)

    checks = r.check_sources(master, a, b, plog, slog)
    print(checks.to_string(index=False))
    if (checks["result"] == "FAIL").any():
        return 1

    comparison = r.compare_annotators(a, b)
    log_checks = r.check_logs_cover_disagreements(comparison, plog, slog)
    print("\n" + log_checks.to_string(index=False))
    if (log_checks["result"] == "FAIL").any():
        return 1

    reconciliation = r.build_reconciliation(comparison, plog, slog)
    reconciled, loaded = r.load_or_create_reconciled(master, reconciliation, ANNOTATION_RECONCILED_XLSX)
    reconciled, merged = r.consolidate_categories(reconciled)
    print(f"\nReconciled workbook: {'loaded existing file' if loaded else 'built from decisions'}; "
          f"FEES_CHARGES merged: {merged}")

    verify = r.verify_reconciled(reconciled, master, reconciliation, loaded)
    print("\n" + verify.to_string(index=False))
    if (verify["result"] == "FAIL").any():
        return 1

    mismatches = r.compare_decisions_with_reconciled(reconciliation, reconciled)
    if not mismatches.empty:
        print(f"\nNOTE: {len(mismatches)} quality-sample review(s) were relabelled after the annotator "
              "agreement / log decision (e.g. emoji-only reviews that were unreadable at first). "
              "Confirm each change was deliberate:")
        print(mismatches.to_string(index=False))

    changes = r.label_changes(master, reconciled, a["reviewId"])
    print("\nLabel changes since the repaired master:\n", changes.groupby("scope")[["primary_changed", "secondary_changed"]].sum())

    print("\n" + r.export_reconciled(reconciled, ANNOTATION_RECONCILED_XLSX, expected_rows=len(master)))
    tables = r.build_report_tables(reconciled, reconciliation, comparison, merged, loaded, changes)
    print(r.write_report(tables, refresh=args.refresh_report))
    print("\nRECONCILIATION OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

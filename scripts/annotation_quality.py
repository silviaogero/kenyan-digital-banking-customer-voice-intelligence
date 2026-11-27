"""Annotation quality report: agreement between annotators A and B.

    python -m scripts.annotation_quality                 # validate, measure, write reports
    python -m scripts.annotation_quality --init-logs     # also create missing disagreement logs

Reads the two quality-assessment workbooks, validates them, and writes
reports/annotation_quality.json plus CSV tables. Exits with status 1 if validation fails.

The disagreement logs in documentation/annotation/ hold the team's hand-written final
categories. This script never overwrites an existing log; --init-logs only creates a log
that does not exist yet.
"""

import argparse
import json
import sys

from src.annotation import quality as q
from src.config import PRIMARY_DISAGREEMENT_LOG, REPORTS_DIR, SECONDARY_DISAGREEMENT_LOG


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--init-logs", action="store_true", help="create disagreement logs that do not exist yet")
    args = parser.parse_args()

    a, b = q.load_annotator_files()
    checks = q.validate_pair(a, b)
    print(checks.to_string(index=False))
    if (checks["result"] == "FAIL").any():
        print("\nValidation failed; agreement was not calculated.")
        return 1

    merged = q.merge_primary(a, b)
    primary = q.agreement_summary(merged[f"{q.PRIMARY}_A"], merged[f"{q.PRIMARY}_B"])
    low, high = q.kappa_confidence_interval(merged[f"{q.PRIMARY}_A"], merged[f"{q.PRIMARY}_B"])
    primary.update(kappa_ci_95=[low, high], kappa_interpretation=q.interpret_kappa(primary["kappa"]))
    sec = q.compare_secondary(a, b)
    secondary = q.secondary_summary(sec)
    secondary["kappa_interpretation"] = q.interpret_kappa(secondary["kappa"])

    REPORTS_DIR.mkdir(exist_ok=True)
    report = {"primary": primary, "secondary": secondary}
    (REPORTS_DIR / "annotation_quality.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    q.confusion_table(merged).to_csv(REPORTS_DIR / "annotation_confusion_matrix.csv")
    q.category_agreement(merged).to_csv(REPORTS_DIR / "annotation_category_agreement.csv", index=False)
    q.agreement_by_group(merged).to_csv(REPORTS_DIR / "annotation_agreement_by_app.csv", index=False)
    q.disagreement_patterns(merged).to_csv(REPORTS_DIR / "annotation_disagreement_patterns.csv", index=False)

    print("\nPrimary category:", json.dumps(primary, indent=2))
    print("\nSecondary category:", json.dumps(secondary, indent=2, default=str))

    if args.init_logs:
        print("\n" + q.write_log(q.build_primary_log(merged), PRIMARY_DISAGREEMENT_LOG, "final_category"))
        print(q.write_log(q.build_secondary_log(sec), SECONDARY_DISAGREEMENT_LOG, "final_secondary_category"))

    if PRIMARY_DISAGREEMENT_LOG.exists():
        log = q.read_log(PRIMARY_DISAGREEMENT_LOG)
        print("\nPrimary log vs current disagreements:", q.log_matches_current_disagreements(log, merged))
        print("Resolution:", q.resolution_summary(log))
    return 0


if __name__ == "__main__":
    sys.exit(main())

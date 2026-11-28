"""Make a blind spot-check file for a second annotator.

    python -m scripts.make_spot_check --size 80

Writes to reports/:
  spot_check_for_annotator.xlsx   reviews with an empty label column (give this to the annotator)
  spot_check_key.csv              the original labels (keep this one)
"""

import argparse

from openpyxl import load_workbook
from openpyxl.worksheet.datavalidation import DataValidation

from src.config import PROJECT_ROOT, RANDOM_STATE
from src.modelling.data import load_modelling_dataset

LABELS = ["APP_PERFORMANCE", "CUSTOMER_SUPPORT", "LOGIN_AUTHENTICATION", "OTHER / UNCLEAR",
          "POSITIVE_EXPERIENCE", "SERVICE_LIMITATIONS", "TRANSACTION_ISSUES"]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--size", type=int, default=80, help="how many targeted reviews to include")
    args = parser.parse_args()

    development, _ = load_modelling_dataset()
    targeted = development[development["label_source"] != "reconciled_1200"]
    sample = targeted.sample(n=args.size, random_state=RANDOM_STATE).sort_values("reviewId")

    out = PROJECT_ROOT / "reports"
    out.mkdir(exist_ok=True)
    sample[["reviewId", "primary_category", "label_source"]].to_csv(out / "spot_check_key.csv", index=False)
    blank = sample[["reviewId", "content"]].assign(your_label="")
    path = out / "spot_check_for_annotator.xlsx"
    blank.to_excel(path, index=False)

    book = load_workbook(path)
    sheet = book.active
    validation = DataValidation(type="list", formula1='"' + ",".join(LABELS) + '"', allow_blank=True)
    sheet.add_data_validation(validation)
    validation.add(f"C2:C{len(blank) + 1}")
    sheet.column_dimensions["B"].width = 90
    sheet.column_dimensions["C"].width = 26
    book.save(path)
    print("Reviews in the spot check:", len(blank))
    print(sample["label_source"].value_counts().to_string())


if __name__ == "__main__":
    main()

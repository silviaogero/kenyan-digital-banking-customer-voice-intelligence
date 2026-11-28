"""Compare the annotator's blind labels with the project labels for the spot-check sample.

Usage: python scripts/spot_check_agreement.py [returned_xlsx]
Needs reports/spot_check_key.csv (private key) and the returned workbook
(default: reports/spot_check_returned.xlsx).
"""
import sys
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"

returned_path = Path(sys.argv[1]) if len(sys.argv) > 1 else REPORTS / "spot_check_returned.xlsx"
key = pd.read_csv(REPORTS / "spot_check_key.csv")
returned = pd.read_excel(returned_path)

returned["your_label"] = returned["your_label"].astype("string").str.strip()
missing = returned["your_label"].isna() | (returned["your_label"] == "")
if missing.any():
    print(f"Warning: {int(missing.sum())} reviews have no label and are skipped.")
returned = returned[~missing]

merged = key.merge(returned[["reviewId", "content", "your_label"]], on="reviewId", how="inner")
print(f"Reviews compared: {len(merged)} of {len(key)} in the sample")

merged["agree"] = merged["primary_category"] == merged["your_label"]
kappa = cohen_kappa_score(merged["primary_category"], merged["your_label"])
print(f"Agreement: {merged['agree'].mean():.1%} ({int(merged['agree'].sum())} of {len(merged)})")
print(f"Cohen's kappa: {kappa:.3f}")

per_class = merged.groupby("primary_category")["agree"].agg(reviews="size", agreed="sum")
per_class["agreement"] = (per_class["agreed"] / per_class["reviews"]).round(3)
print("\nAgreement by project label:")
print(per_class.to_string())

print("\nAgreement by label source:")
print(merged.groupby("label_source")["agree"].agg(reviews="size", agreement="mean").round(3).to_string())

disagreements = merged.loc[~merged["agree"], ["reviewId", "content", "primary_category", "your_label", "label_source"]]
out = REPORTS / "spot_check_disagreements.csv"
disagreements.to_csv(out, index=False)
print(f"\nSaved {len(disagreements)} disagreements to {out}")
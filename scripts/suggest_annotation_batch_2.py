"""Pick a second annotation batch aimed at the weakest categories (mostly negative reviews).

    python -m scripts.suggest_annotation_batch_2 --size 200

Needs only the processed dataset and the reconciled labels. Reviews already in an earlier
batch file are excluded.

Writes two files:
  data/labelled/next_annotation_batch_2.csv     for annotators: details plus empty label columns
  reports/annotation_batch_2_selection_log.csv  for the team: why each review was chosen

Do not give annotators the selection log. It holds the category each review was picked
for and the model's guess, which would bias the labels.
"""

import argparse
import re
import warnings
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.config import (ANNOTATION_RECONCILED_XLSX, LABELLED_DIR, NEXT_ANNOTATION_BATCH_CSV,
                        PROCESSED_CSV, RANDOM_STATE, REPORTS_DIR)
from src.modelling.targeted_batch import (
    APP_PERFORMANCE, CUSTOMER_SUPPORT, OTHER_UNCLEAR, TRANSACTION_ISSUES,
    annotator_file, suggest_targeted_batch, summarise)

TEXT_COLUMN = "content_emoji_text"   # the text the models are trained on
BATCH_2_CSV = LABELLED_DIR / "next_annotation_batch_2.csv"
SELECTION_LOG_CSV = REPORTS_DIR / "annotation_batch_2_selection_log.csv"


def normalise(text) -> str:
    """Lowercase, drop punctuation, collapse spaces: used only to spot repeated texts."""
    if not isinstance(text, str):
        return ""
    text = re.sub(r"[!\"#$%&'()*+,\-./:;<=>?@\[\\\]^_`{|}~]", " ", text.lower())
    return re.sub(r"\s+", " ", text).strip()


def load_processed() -> pd.DataFrame:
    data = pd.read_csv(PROCESSED_CSV)
    column = TEXT_COLUMN if TEXT_COLUMN in data.columns else "content"
    return data.drop(columns=[c for c in ["content"] if c != column and c in data.columns]) \
               .rename(columns={column: "content"})


def load_labelled(processed: pd.DataFrame) -> pd.DataFrame:
    labels = pd.read_excel(ANNOTATION_RECONCILED_XLSX)[["reviewId", "primary_category"]]
    text = processed[["reviewId", "content"]]
    return labels.merge(text, on="reviewId", how="inner", validate="one_to_one")


def read_earlier_batches(paths) -> pd.DataFrame:
    frames = [pd.read_csv(p, encoding="utf-8-sig")[["reviewId", "content"]] for p in paths if Path(p).exists()]
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=["reviewId", "content"])


def build_pool(processed, taken_ids, taken_texts, min_words: int = 4) -> pd.DataFrame:
    pool = processed[~processed["reviewId"].isin(set(taken_ids))].copy()
    pool = pool[pool["content"].astype(str).str.split().str.len() >= min_words]
    pool["_norm"] = pool["content"].map(normalise)
    pool = pool[~pool["_norm"].isin({normalise(t) for t in taken_texts})]
    return pool.drop_duplicates("_norm").drop(columns="_norm").reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--size", type=int, default=200)
    parser.add_argument("--support", type=int, default=50, help="reviews picked for CUSTOMER_SUPPORT")
    parser.add_argument("--transactions", type=int, default=50, help="reviews picked for TRANSACTION_ISSUES")
    parser.add_argument("--other", type=int, default=40, help="reviews picked for OTHER / UNCLEAR")
    parser.add_argument("--performance", type=int, default=40, help="reviews picked for APP_PERFORMANCE")
    parser.add_argument("--mco-min", type=int, default=25, help="minimum MCo-opCash reviews (if available)")
    parser.add_argument("--exclude", nargs="*", default=[str(NEXT_ANNOTATION_BATCH_CSV)],
                        help="earlier batch files whose reviews must not be picked again")
    args = parser.parse_args()
    warnings.filterwarnings("ignore")

    processed = load_processed()
    labelled = load_labelled(processed)
    earlier = read_earlier_batches(args.exclude)
    taken_ids = list(labelled["reviewId"]) + list(earlier["reviewId"])
    taken_texts = list(labelled["content"]) + list(earlier["content"])

    pool = build_pool(processed, taken_ids, taken_texts)
    model = Pipeline([
        ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, max_df=0.95, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=RANDOM_STATE)),
    ]).fit(labelled["content"], labelled["primary_category"])
    quotas = {CUSTOMER_SUPPORT: args.support, TRANSACTION_ISSUES: args.transactions,
              OTHER_UNCLEAR: args.other, APP_PERFORMANCE: args.performance}
    log = suggest_targeted_batch(model, pool, size=args.size, quotas=quotas,
                                 min_per_app={"MCo-opCash": args.mco_min})

    SELECTION_LOG_CSV.parent.mkdir(parents=True, exist_ok=True)
    log.to_csv(SELECTION_LOG_CSV, index=False, encoding="utf-8-sig")
    annotator_file(log).to_csv(BATCH_2_CSV, index=False, encoding="utf-8-sig")

    info = summarise(log)
    print(f"{info['reviews']} reviews chosen from a pool of {len(pool)}")
    print(f"Rated 1-2 stars: {100 * info['rated_1_2_stars_share']:.0f}%")
    print("By selection:", info["by_selection"])
    print("By app:", info["by_app"])
    print(f"For annotators: {BATCH_2_CSV}")
    print(f"Selection log (keep from annotators): {SELECTION_LOG_CSV}")


if __name__ == "__main__":
    main()

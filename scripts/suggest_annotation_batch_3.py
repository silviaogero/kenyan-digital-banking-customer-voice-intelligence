"""Pick a third annotation batch (100 reviews) for LOGIN_AUTHENTICATION and SERVICE_LIMITATIONS.

    python -m scripts.suggest_annotation_batch_3

Same method and safeguards as batch 2: mostly 1-2 star reviews, nothing already labelled or
in batch 1 or 2, annotators never see the model's guess. For modelling only.

Writes:
  data/labelled/next_annotation_batch_3.csv     for the annotator
  reports/annotation_batch_3_selection_log.csv  for the team (do not share with annotators)
"""

import argparse
import warnings

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from src.config import LABELLED_DIR, NEXT_ANNOTATION_BATCH_CSV, RANDOM_STATE, REPORTS_DIR
from scripts.suggest_annotation_batch_2 import build_pool, load_labelled, load_processed, read_earlier_batches
from src.modelling.targeted_batch import (
    LOGIN_AUTHENTICATION, SERVICE_LIMITATIONS, annotator_file, suggest_targeted_batch, summarise)

BATCH_3_CSV = LABELLED_DIR / "next_annotation_batch_3.csv"
SELECTION_LOG_CSV = REPORTS_DIR / "annotation_batch_3_selection_log.csv"
EARLIER = [str(NEXT_ANNOTATION_BATCH_CSV), str(LABELLED_DIR / "next_annotation_batch_2.csv")]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--size", type=int, default=100)
    parser.add_argument("--login", type=int, default=50, help="reviews picked for LOGIN_AUTHENTICATION")
    parser.add_argument("--limitations", type=int, default=50, help="reviews picked for SERVICE_LIMITATIONS")
    parser.add_argument("--mco-min", type=int, default=10, help="minimum MCo-opCash reviews (if available)")
    parser.add_argument("--exclude", nargs="*", default=EARLIER, help="earlier batch files to exclude")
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
    quotas = {LOGIN_AUTHENTICATION: args.login, SERVICE_LIMITATIONS: args.limitations}
    log = suggest_targeted_batch(model, pool, size=args.size, quotas=quotas,
                                 min_per_app={"MCo-opCash": args.mco_min})

    SELECTION_LOG_CSV.parent.mkdir(parents=True, exist_ok=True)
    log.to_csv(SELECTION_LOG_CSV, index=False, encoding="utf-8-sig")
    annotator_file(log).to_csv(BATCH_3_CSV, index=False, encoding="utf-8-sig")

    info = summarise(log)
    print(f"{info['reviews']} reviews chosen from a pool of {len(pool)}")
    print(f"Rated 1-2 stars: {100 * info['rated_1_2_stars_share']:.0f}%")
    print("By selection:", info["by_selection"])
    print("By app:", info["by_app"])
    print(f"For annotator: {BATCH_3_CSV}")
    print(f"Selection log (keep from annotator): {SELECTION_LOG_CSV}")


if __name__ == "__main__":
    main()

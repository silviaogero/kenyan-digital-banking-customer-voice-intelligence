"""Count how often the glossary expressions recur in the unlabelled reviews, and list candidate new ones.

    python -m scripts.glossary_recurrence

Only reviews that are NOT labelled (not in the reconciled 1,200, the expansion workbook or the
annotation batches) are read, so the test set and every label stay out of this step.

Writes two files to reports/:
  glossary_recurrence.csv   the current glossary expressions with their counts in the unlabelled reviews
  glossary_candidates.csv   frequent words that are not standard English, for a reviewer to keep or drop
"""

import argparse
import re
from collections import Counter

import pandas as pd
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

from src.config import (ANNOTATION_RECONCILED_XLSX, LABELLED_DIR, MODELLING_EXPANSION_XLSX,
                        PROCESSED_CSV, PROJECT_ROOT)

GLOSSARY_CSV = PROJECT_ROOT / "data" / "processed" / "sheng_glossary.csv"
REPORTS_DIR = PROJECT_ROOT / "reports"


def normalise(text) -> str:
    """Lowercase, keep letters, digits and spaces, collapse spaces."""
    if not isinstance(text, str):
        return ""
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text.lower())).strip()


def english_words() -> set:
    """A standard English word list from NLTK, or an empty set if it cannot be loaded."""
    try:
        import nltk
        from nltk.corpus import words
        try:
            return {w.lower() for w in words.words()}
        except LookupError:
            nltk.download("words", quiet=True)
            return {w.lower() for w in words.words()}
    except Exception:
        print("Could not load an English word list, so common English words will not be removed.")
        return set()


def unlabelled_reviews() -> pd.DataFrame:
    data = pd.read_csv(PROCESSED_CSV)
    column = "content_emoji_text" if "content_emoji_text" in data.columns else "content"
    labelled = set(pd.read_excel(ANNOTATION_RECONCILED_XLSX)["reviewId"].astype(str))
    if MODELLING_EXPANSION_XLSX.exists():
        labelled |= set(pd.read_excel(MODELLING_EXPANSION_XLSX)["reviewId"].astype(str))
    for path in LABELLED_DIR.glob("next_annotation_batch*.csv"):
        labelled |= set(pd.read_csv(path, encoding="utf-8-sig")["reviewId"].astype(str))
    data = data[~data["reviewId"].astype(str).isin(labelled)]
    return pd.DataFrame({"reviewId": data["reviewId"], "text": data[column].map(normalise)})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--min-reviews", type=int, default=5, help="a candidate must appear in this many reviews")
    parser.add_argument("--top", type=int, default=300, help="how many candidates to list")
    args = parser.parse_args()

    pool = unlabelled_reviews()
    print("Unlabelled reviews read:", len(pool))
    REPORTS_DIR.mkdir(exist_ok=True)

    glossary = pd.read_csv(GLOSSARY_CSV)
    padded = " " + pool["text"] + " "
    glossary["unlabelled_review_count"] = [
        int(padded.str.contains(f" {normalise(expr)} ", regex=False).sum()) for expr in glossary["Expression"]]
    glossary[["Expression", "Language_Style", "Corpus_Count", "unlabelled_review_count"]] \
        .to_csv(REPORTS_DIR / "glossary_recurrence.csv", index=False, encoding="utf-8-sig")
    print(glossary[["Expression", "unlabelled_review_count"]].to_string(index=False))
    seen = int((glossary["unlabelled_review_count"] >= args.min_reviews).sum())
    print(f"{seen} of {len(glossary)} expressions appear in at least {args.min_reviews} unlabelled reviews")

    known = {w for expr in glossary["Expression"] for w in normalise(expr).split()}
    english = english_words()
    counts = Counter(w for text in pool["text"] for w in set(text.split())
                     if len(w) >= 3 and w.isalpha() and w not in ENGLISH_STOP_WORDS and w not in english)
    rows = []
    for word, count in counts.most_common():
        if count < args.min_reviews or len(rows) >= args.top:
            break
        examples = pool.loc[pool["text"].str.contains(rf"\b{re.escape(word)}\b"), "text"]
        rows.append({"word": word, "unlabelled_review_count": count, "already_in_glossary": word in known,
                     "example_review": examples.iloc[0][:140], "keep (yes/no)": "", "meaning": "", "plain_english_paraphrase": ""})
    pd.DataFrame(rows).to_csv(REPORTS_DIR / "glossary_candidates.csv", index=False, encoding="utf-8-sig")
    print(f"{len(rows)} candidate words saved to reports/glossary_candidates.csv")


if __name__ == "__main__":
    main()

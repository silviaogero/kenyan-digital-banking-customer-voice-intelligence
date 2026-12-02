"""Generate the TF-IDF word clouds used in the EDA notebook and the presentation.

Run from the project root:
    python -m scripts.generate_wordclouds
    python -m scripts.generate_wordclouds --output-dir /tmp/wc_check     (leaves presentation/ untouched)
    python -m scripts.generate_wordclouds --only apps ratings complaints

Reads data/processed and the reconciled annotations; only writes PNG files to the output folder.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from src.analysis.eda_prep import load_processed_reviews, load_reconciled_annotations  # noqa: E402
from src.analysis.term_analysis import (  # noqa: E402
    PRESENTATION_DIR,
    build_complaint_texts,
    clean_content,
    generate_app_clouds,
    generate_complaint_clouds,
    generate_rating_clouds,
)

GROUPS = ("apps", "ratings", "complaints")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output-dir", type=Path, default=PRESENTATION_DIR,
                        help="folder for the PNG files (default: presentation/)")
    parser.add_argument("--only", nargs="+", choices=GROUPS, default=list(GROUPS),
                        help="which sets of clouds to draw (default: all)")
    args = parser.parse_args(argv)

    try:
        import wordcloud  # noqa: F401
    except ImportError:
        print("The 'wordcloud' package is not installed. Run: pip install -r requirements.txt")
        return 1

    df_proc = clean_content(load_processed_reviews())
    print(f"Loaded processed reviews: {len(df_proc):,}")
    options = {"output_dir": args.output_dir, "show": False}

    _, vectorizer = generate_app_clouds(df_proc, **options) if "apps" in args.only else (None, None)
    if "ratings" in args.only:
        if vectorizer is None:
            from src.analysis.term_analysis import fit_shared_vectorizer
            vectorizer = fit_shared_vectorizer(df_proc["content"])
        generate_rating_clouds(df_proc, vectorizer, **options)
    if "complaints" in args.only:
        complaints, cat_col = build_complaint_texts(load_reconciled_annotations(), df_proc)
        generate_complaint_clouds(complaints, cat_col, **options)
    print(f"\nWord clouds written to {args.output_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

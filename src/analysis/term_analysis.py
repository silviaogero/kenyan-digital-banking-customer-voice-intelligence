"""TF-IDF term analysis and word clouds for the EDA notebook and ``scripts/generate_wordclouds.py``.

``wordcloud`` is imported only when a cloud is drawn, so the rest of the module (and the tests)
work without it installed.
"""

from __future__ import annotations

import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from src.config import APPS, PROJECT_ROOT, RANDOM_STATE, STOPWORDS

PRESENTATION_DIR = PROJECT_ROOT / "presentation"
TOKEN_PATTERN = r"(?u)\b[a-zA-Z]{2,}\b"
EXCLUDED_COMPLAINT_CATEGORY = "POSITIVE_EXPERIENCE"

# Cloud colour map and bar colour for each app; unknown apps fall back to viridis/blue.
APP_STYLES = {
    "Equity Mobile": ("Reds", "#9b2c2c"),
    "KCB Mobile": ("Greens", "#276749"),
    "MCo-opCash": ("Blues", "#2b6cb0"),
}
CATEGORY_COLUMN_CANDIDATES = ["primary_category", "reconciled_category", "category", "label"]


def slugify(text: str) -> str:
    """File-name-safe version of an app or category name (matches the original notebook)."""
    return text.lower().replace(" / ", "_").replace(" ", "_").replace("-", "_")


def clean_content(df: pd.DataFrame, column: str = "content") -> pd.DataFrame:
    """Return a copy whose text column is a string with no missing values."""
    out = df.copy()
    out[column] = out[column].fillna("").astype(str)
    return out


def fit_shared_vectorizer(texts, min_df: int = 3, max_df: float = 0.90) -> TfidfVectorizer:
    """One vectorizer fitted on every review so IDF down-weights terms common to all apps."""
    return TfidfVectorizer(
        ngram_range=(1, 2),
        stop_words=list(STOPWORDS),
        min_df=min_df,
        max_df=max_df,
        token_pattern=TOKEN_PATTERN,
        sublinear_tf=True,
    ).fit(texts)


def compute_tfidf_scores(texts, vectorizer: TfidfVectorizer | None = None) -> dict:
    """Mean TF-IDF score per term (unigrams and bigrams) for a group of reviews.

    Without a vectorizer, one is fitted on the group itself (min_df 2 for 20+ reviews, else 1).
    Returns an empty dict when no term has a positive score.
    """
    clean = pd.Series(texts).fillna("").astype(str)
    clean = clean[clean.str.strip() != ""]
    if vectorizer is None:
        min_df = 2 if len(clean) >= 20 else 1
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words=list(STOPWORDS),
            min_df=min_df,
            max_df=0.95,
            token_pattern=TOKEN_PATTERN,
            sublinear_tf=True,
        )
        try:
            matrix = vectorizer.fit_transform(clean)
        except ValueError:  # no usable words (empty text or only stop words)
            return {}
    else:
        matrix = vectorizer.transform(clean)
    names = np.array(vectorizer.get_feature_names_out())
    means = np.asarray(matrix.mean(axis=0)).ravel()
    return {term: float(score) for term, score in zip(names, means) if score > 0}


def top_terms(scores: dict, n: int = 15) -> pd.DataFrame:
    """The n highest-scoring terms, ordered for a horizontal bar chart (best at the top)."""
    top = sorted(scores.items(), key=lambda item: item[1], reverse=True)[:n]
    return pd.DataFrame(top, columns=["term", "tfidf"]).iloc[::-1]


def plot_wordcloud_and_bars(
    texts,
    title,
    n_count,
    save_filename=None,
    colormap="viridis",
    bar_color="#2b6cb0",
    vectorizer=None,
    output_dir: Path | None = None,
    show=True,
):
    """TF-IDF word cloud beside a top-15 bar chart.

    A PNG is written only when both ``save_filename`` and ``output_dir`` are given, so calling
    this from a notebook with no ``output_dir`` never touches the presentation folder.
    """
    from wordcloud import WordCloud

    scores = compute_tfidf_scores(texts, vectorizer)
    if not scores:
        print(f"No valid terms found for: {title}")
        return None
    top_df = top_terms(scores)

    fig, axes = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [1.3, 1]})
    cloud = WordCloud(
        width=900, height=500, background_color="white", colormap=colormap,
        max_words=80, random_state=RANDOM_STATE,
    ).generate_from_frequencies(scores)
    axes[0].imshow(cloud, interpolation="bilinear")
    axes[0].axis("off")
    axes[0].set_title(f"{title} (n = {n_count:,})", fontsize=13, fontweight="bold", pad=12)

    axes[1].barh(top_df["term"], top_df["tfidf"], color=bar_color)
    axes[1].set_title("Top 15 Terms (Mean TF-IDF)", fontsize=12, fontweight="bold", pad=12)
    axes[1].set_xlabel("Mean TF-IDF Score")
    axes[1].grid(axis="x", linestyle="--", alpha=0.4)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    plt.tight_layout()

    if save_filename and output_dir is not None:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        out_path = output_dir / save_filename
        plt.savefig(out_path, dpi=200, bbox_inches="tight")
        print(f"Saved: {out_path.name}")
    if show:
        plt.show()
    else:
        plt.close(fig)
    return fig


def find_category_column(df: pd.DataFrame) -> str:
    """Name of the label column in a reconciled-annotation table."""
    column = next((c for c in CATEGORY_COLUMN_CANDIDATES if c in df.columns), None)
    if column is None:
        raise ValueError(f"Could not find category column in {df.columns.tolist()}")
    return column


def build_complaint_texts(df_reconciled: pd.DataFrame, df_proc: pd.DataFrame) -> tuple[pd.DataFrame, str]:
    """Join reconciled labels to review text and drop POSITIVE_EXPERIENCE. Returns (table, label column)."""
    cat_col = find_category_column(df_reconciled)
    merged = df_reconciled[["reviewId", cat_col]].merge(
        df_proc[["reviewId", "content"]], on="reviewId", how="inner"
    )
    complaints = merged[merged[cat_col] != EXCLUDED_COMPLAINT_CATEGORY].copy()
    return complaints, cat_col


def generate_app_clouds(df_proc, apps=APPS, **kwargs):
    """One cloud per app, all scored against a shared vectorizer."""
    vectorizer = fit_shared_vectorizer(df_proc["content"])
    figures = []
    for app in apps:
        subset = df_proc[df_proc["app_name"] == app]
        cmap, colour = APP_STYLES.get(app, ("viridis", "#2b6cb0"))
        figures.append(plot_wordcloud_and_bars(
            subset["content"], f"Word Cloud — {app}", len(subset),
            save_filename=f"wc_app_{slugify(app)}.png", colormap=cmap, bar_color=colour,
            vectorizer=vectorizer, **kwargs))
    return figures, vectorizer


def generate_rating_clouds(df_proc, vectorizer, **kwargs):
    """Unhappy (1-2 stars) and happy (4-5 stars) clouds."""
    low = df_proc[df_proc["score"].isin([1, 2])]
    high = df_proc[df_proc["score"].isin([4, 5])]
    return [
        plot_wordcloud_and_bars(low["content"], "Unhappy Reviews (1–2 Stars)", len(low),
                                save_filename="wc_rating_1_2_stars.png", colormap="OrRd",
                                bar_color="#c53030", vectorizer=vectorizer, **kwargs),
        plot_wordcloud_and_bars(high["content"], "Happy Reviews (4–5 Stars)", len(high),
                                save_filename="wc_rating_4_5_stars.png", colormap="YlGn",
                                bar_color="#2f855a", vectorizer=vectorizer, **kwargs),
    ]


def generate_complaint_clouds(df_complaints, cat_col, **kwargs):
    """One cloud per complaint category, each fitted on its own reviews."""
    figures = []
    for category, grp in df_complaints.groupby(cat_col):
        figures.append(plot_wordcloud_and_bars(
            grp["content"], f"Complaint Category — {category}", len(grp),
            save_filename=f"wc_complaint_{slugify(category)}.png", colormap="magma",
            bar_color="#6b46c1", **kwargs))
    return figures

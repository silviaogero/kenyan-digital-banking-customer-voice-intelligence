"""Sentiment fields for the dashboards (not used by the classifier).

Two columns, kept in their own file, ``review_sentiment.csv``:

    sentiment_rating   from the star rating: 1-2 negative, 3 neutral, 4-5 positive (headline)
    sentiment_text     from the review text with VADER: score >= 0.05 positive,
                       <= -0.05 negative, otherwise neutral
    sentiment_score    the VADER compound score, -1 to 1

VADER only understands English, so Kiswahili and Sheng reviews tend to score as neutral.
That is why the rating-based column is the headline and the text-based one is secondary.
"""

from __future__ import annotations

import pandas as pd

SENTIMENT_COLUMNS = ["review_id", "sentiment_rating", "sentiment_text", "sentiment_score"]
POSITIVE, NEUTRAL, NEGATIVE = "positive", "neutral", "negative"
VADER_THRESHOLD = 0.05


def rating_sentiment(rating) -> str | None:
    """Sentiment label from a 1-5 star rating, or None when the rating is missing."""
    if pd.isna(rating):
        return None
    rating = int(rating)
    if rating <= 2:
        return NEGATIVE
    if rating == 3:
        return NEUTRAL
    return POSITIVE


def label_from_score(score: float) -> str:
    """Sentiment label from a VADER compound score."""
    if score >= VADER_THRESHOLD:
        return POSITIVE
    if score <= -VADER_THRESHOLD:
        return NEGATIVE
    return NEUTRAL


def text_scores(texts) -> list[float]:
    """VADER compound score for each text. Needs the ``vaderSentiment`` package."""
    try:
        from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    except ImportError as error:
        raise ImportError(
            "vaderSentiment is not installed. Run: pip install vaderSentiment"
        ) from error
    analyzer = SentimentIntensityAnalyzer()
    return [analyzer.polarity_scores(str(text))["compound"] for text in texts]


def build_sentiment(reviews: pd.DataFrame, include_text: bool = True) -> pd.DataFrame:
    """One row per review with its sentiment fields."""
    out = pd.DataFrame({"review_id": reviews["review_id"].astype(str)})
    out["sentiment_rating"] = reviews["rating"].map(rating_sentiment).values
    if include_text:
        scores = text_scores(reviews["review_text"].fillna(""))
        out["sentiment_score"] = scores
        out["sentiment_text"] = [label_from_score(s) for s in scores]
    else:
        out["sentiment_score"] = float("nan")
        out["sentiment_text"] = pd.NA
    return out[SENTIMENT_COLUMNS]

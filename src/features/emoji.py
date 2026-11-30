"""Reusable emoji extraction, conversion, and feature engineering utilities."""

from __future__ import annotations

import re
from typing import Any

import emoji
import pandas as pd

# Emojis associated with positive expressions
POSITIVE_EMOJIS: set[str] = {
    "👍", "👌", "💗", "💕", "❤️",
    "😍", "👏", "😊",
}

# Emojis associated with negative expressions
NEGATIVE_EMOJIS: set[str] = {
    "😡", "👎", "😔", "😢",
    "😠", "😞",
}

EMOJI_FEATURE_COLUMNS: list[str] = [
    "emoji_present",
    "emoji_count",
    "unique_emoji_count",
    "positive_emoji_count",
    "negative_emoji_count",
]


def extract_emojis(text: Any) -> list[str]:
    """Extract all emojis from a customer review."""
    if pd.isna(text):
        return []

    return [item["emoji"] for item in emoji.emoji_list(str(text))]


def tokenize_with_emojis(text: Any) -> list[str]:
    """Tokenize words and preserve original emoji sequences in order."""
    if pd.isna(text):
        return []

    text_str = str(text)

    word_matches = [
        (match.start(), match.end(), match.group())
        for match in re.finditer(r"\w+", text_str, flags=re.UNICODE)
    ]

    emoji_matches = [
        (item["match_start"], item["match_end"], item["emoji"])
        for item in emoji.emoji_list(text_str)
    ]

    all_matches = word_matches + emoji_matches
    all_matches.sort(key=lambda item: item[0])

    return [token for _, _, token in all_matches]


def convert_emojis_to_text(text: Any) -> str:
    """Convert emojis in a customer review into readable text descriptions."""
    if pd.isna(text):
        return ""

    return emoji.demojize(str(text))


def extract_emoji_features(text: Any) -> dict[str, int]:
    """Extract numerical emoji-related features from a single review."""
    extracted = extract_emojis(text)

    return {
        "emoji_present": int(len(extracted) > 0),
        "emoji_count": len(extracted),
        "unique_emoji_count": len(set(extracted)),
        "positive_emoji_count": sum(
            symbol in POSITIVE_EMOJIS for symbol in extracted
        ),
        "negative_emoji_count": sum(
            symbol in NEGATIVE_EMOJIS for symbol in extracted
        ),
    }


def extract_emoji_features_df(texts: pd.Series) -> pd.DataFrame:
    """Extract the 5 numerical emoji features for a Series of reviews."""
    return pd.DataFrame(
        texts.apply(extract_emoji_features).tolist(),
        index=texts.index,
        columns=EMOJI_FEATURE_COLUMNS,
    )
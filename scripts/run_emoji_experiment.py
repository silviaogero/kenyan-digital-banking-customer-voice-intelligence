"""Run Emoji Representation Experiments A, B, and C and export results."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

# Ensure project root is on sys.path when running as a standalone script
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.features.emoji import (
    EMOJI_FEATURE_COLUMNS,
    convert_emojis_to_text,
    extract_emoji_features_df,
    tokenize_with_emojis,
)

RANDOM_STATE = 42
DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "labelled"
    / "kenyan_banking_reviews_annotation_repaired.xlsx"
)
RESULTS_PATH = PROJECT_ROOT / "reports" / "emoji_experiment_results.csv"


def load_and_prepare_data(data_path: Path = DATA_PATH) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load annotated reviews and create a stratified 80/20 train-test split."""
    df = pd.read_excel(data_path)

    experiment_df = df[["reviewId", "content", "primary_category"]].copy()
    experiment_df = experiment_df.dropna(subset=["primary_category", "content"])
    experiment_df = experiment_df[
        experiment_df["content"].astype(str).str.strip().ne("")
    ].copy()
    experiment_df.reset_index(drop=True, inplace=True)

    X_train, X_test, y_train, y_test = train_test_split(
        experiment_df["content"],
        experiment_df["primary_category"],
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=experiment_df["primary_category"],
    )

    train_data = pd.DataFrame(
        {
            "reviewId": experiment_df.loc[X_train.index, "reviewId"],
            "content": X_train,
            "primary_category": y_train,
        }
    )
    test_data = pd.DataFrame(
        {
            "reviewId": experiment_df.loc[X_test.index, "reviewId"],
            "content": X_test,
            "primary_category": y_test,
        }
    )
    return train_data, test_data


def evaluate_predictions(
    experiment_name: str, y_true: pd.Series, y_pred: pd.Series
) -> dict[str, str | float]:
    """Compute standardized classification metrics for an experiment."""
    return {
        "Experiment": experiment_name,
        "Accuracy": accuracy_score(y_true, y_pred),
        "Weighted Precision": precision_score(
            y_true, y_pred, average="weighted", zero_division=0
        ),
        "Weighted Recall": recall_score(
            y_true, y_pred, average="weighted", zero_division=0
        ),
        "Macro F1": f1_score(y_true, y_pred, average="macro", zero_division=0),
        "Weighted F1": f1_score(y_true, y_pred, average="weighted", zero_division=0),
    }


def run_experiments(
    data_path: Path = DATA_PATH,
    save_path: Path | None = RESULTS_PATH,
) -> pd.DataFrame:
    """Execute Experiments A, B, and C and return a consolidated results table."""
    train_data, test_data = load_and_prepare_data(data_path)
    y_train = train_data["primary_category"]
    y_test = test_data["primary_category"]

    results = []

    # Experiment A: Retain Original Emojis
    model_a = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    tokenizer=tokenize_with_emojis,
                    token_pattern=None,
                    lowercase=True,
                    ngram_range=(1, 1),
                    min_df=1,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
    model_a.fit(train_data["content"], y_train)
    y_pred_a = model_a.predict(test_data["content"])
    results.append(evaluate_predictions("A - Retain Original Emojis", y_test, y_pred_a))

    # Experiment B: Emoji Text Descriptions
    X_train_b = train_data["content"].apply(convert_emojis_to_text)
    X_test_b = test_data["content"].apply(convert_emojis_to_text)

    model_b = Pipeline(
        [
            (
                "tfidf",
                TfidfVectorizer(
                    lowercase=True,
                    ngram_range=(1, 1),
                    min_df=1,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
    model_b.fit(X_train_b, y_train)
    y_pred_b = model_b.predict(X_test_b)
    results.append(
        evaluate_predictions("B - Emoji Text Descriptions", y_test, y_pred_b)
    )

    # Experiment C: Emoji Feature Engineering
    train_emoji_features = extract_emoji_features_df(train_data["content"])
    test_emoji_features = extract_emoji_features_df(test_data["content"])

    train_data_c = pd.concat(
        [train_data[["content"]], train_emoji_features[EMOJI_FEATURE_COLUMNS]],
        axis=1,
    )
    test_data_c = pd.concat(
        [test_data[["content"]], test_emoji_features[EMOJI_FEATURE_COLUMNS]],
        axis=1,
    )

    preprocessor_c = ColumnTransformer(
        transformers=[
            (
                "text",
                TfidfVectorizer(
                    tokenizer=tokenize_with_emojis,
                    token_pattern=None,
                    lowercase=True,
                    ngram_range=(1, 1),
                    min_df=1,
                ),
                "content",
            ),
            (
                "emoji_features",
                StandardScaler(with_mean=False),
                EMOJI_FEATURE_COLUMNS,
            ),
        ]
    )

    model_c = Pipeline(
        [
            ("preprocessor", preprocessor_c),
            (
                "classifier",
                LogisticRegression(
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
    model_c.fit(train_data_c, y_train)
    y_pred_c = model_c.predict(test_data_c)
    results.append(
        evaluate_predictions("C - Emoji Feature Engineering", y_test, y_pred_c)
    )

    results_df = pd.DataFrame(results)

    if save_path is not None:
        save_path.parent.mkdir(parents=True, exist_ok=True)
        results_df.to_csv(save_path, index=False)

    return results_df


if __name__ == "__main__":
    results_table = run_experiments()
    print("\nEMOJI REPRESENTATION EXPERIMENT RESULTS")
    print("=" * 85)
    print(results_table.to_string(index=False))
    print(f"\nSaved results table to: {RESULTS_PATH}")
"""Create reproducible, stratified, group-aware modelling splits."""

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.config import LABELLED_DIR, RANDOM_STATE


OUTER_SPLIT_SEED = 7
FROZEN_TEST_IDS = LABELLED_DIR / "test_review_ids.csv"


def normalise_review_text(data):
    """Normalise review text so identical reviews share one group."""
    return (
        data["content"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )


def split_dataset(data):
    """Create an approximately 75/25 development and test split.

    If test_review_ids.csv exists, those reviews are the test set in every environment,
    so the split does not depend on the scikit-learn version.
    """
    data = data.copy()
    if FROZEN_TEST_IDS.exists():
        frozen = set(pd.read_csv(FROZEN_TEST_IDS)["reviewId"].astype(str))
        is_test = data["reviewId"].astype(str).isin(frozen)
        return data[~is_test].copy(), data[is_test].copy()
    groups = normalise_review_text(data)

    splitter = StratifiedGroupKFold(
        n_splits=4,
        shuffle=True,
        random_state=OUTER_SPLIT_SEED,
    )

    development_indices, test_indices = next(
        splitter.split(
            X=data["content"],
            y=data["primary_category"],
            groups=groups,
        )
    )

    development_data = data.iloc[development_indices].copy()
    test_data = data.iloc[test_indices].copy()

    return development_data, test_data


def make_cv_splits(data, n_splits=5):
    """Create shared stratified, group-aware CV folds using seed 42."""
    groups = normalise_review_text(data)

    splitter = StratifiedGroupKFold(
        n_splits=n_splits,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    return list(
        splitter.split(
            X=data["content"],
            y=data["primary_category"],
            groups=groups,
        )
    )
"""Create reproducible, group-aware training and test splits."""

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.config import RANDOM_STATE


def split_dataset(data):
    """Create an approximately 80/20 stratified split.

    Identical normalised review texts are kept in the same split.
    """

    data = data.copy()

    groups = (
        data["content"]
        .fillna("")
        .astype(str)
        .str.lower()
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    train_indices, test_indices = next(
        splitter.split(
            X=data["content"],
            y=data["primary_category"],
            groups=groups,
        )
    )

    train_data = data.iloc[train_indices].copy()
    test_data = data.iloc[test_indices].copy()

    return train_data, test_data
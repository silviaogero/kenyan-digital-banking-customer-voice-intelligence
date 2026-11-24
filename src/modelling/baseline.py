"""Majority-class baseline for banking review classification."""

from sklearn.dummy import DummyClassifier
from sklearn.pipeline import Pipeline


def build_majority_baseline():
    """Build a classifier that always predicts the most common category."""
    return Pipeline([
        ("classifier", DummyClassifier(strategy="most_frequent"))
    ])
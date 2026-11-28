import pandas as pd
import pytest

from src.analysis.eda import (
    compute_app_version_summary,
    compute_average_rating_by_app,
    compute_category_distribution_by_app,
    compute_low_rating_share_by_app,
    compute_monthly_review_volumes,
    compute_rating_distribution_by_category,
)


@pytest.fixture
def sample_reviews():
    return pd.DataFrame(
        {
            "app_name": ["Equity Mobile", "Equity Mobile", "KCB Mobile", "KCB Mobile"],
            "score": [5, 1, 2, 4],
            "at": ["2025-01-10", "2025-01-20", "2025-02-05", "2025-02-15"],
            "reviewCreatedVersion": ["1.0", "1.0", "2.1", None],
            "primary_category": [
                "POSITIVE_EXPERIENCE",
                "APP_PERFORMANCE",
                "LOGIN_AUTHENTICATION",
                "POSITIVE_EXPERIENCE",
            ],
        }
    )


def test_monthly_review_volumes(sample_reviews):
    res = compute_monthly_review_volumes(sample_reviews)
    assert list(res.columns) == ["year_month", "app_name", "review_count"]
    assert res["review_count"].sum() == 4


def test_average_rating_by_app(sample_reviews):
    res = compute_average_rating_by_app(sample_reviews)
    assert set(res["app_name"]) == {"Equity Mobile", "KCB Mobile"}
    assert res.loc[res["app_name"] == "Equity Mobile", "avg_rating"].iloc[0] == 3.0


def test_low_rating_share_by_app(sample_reviews):
    res = compute_low_rating_share_by_app(sample_reviews)
    assert res.loc[res["app_name"] == "Equity Mobile", "low_rating_share_pct"].iloc[0] == 50.0


def test_app_version_summary(sample_reviews):
    res = compute_app_version_summary(sample_reviews)
    assert "Unknown" in res["reviewCreatedVersion"].values


def test_category_distribution_by_app(sample_reviews):
    res = compute_category_distribution_by_app(sample_reviews)
    assert res.groupby("app_name")["share_pct"].sum().eq(100.0).all()


def test_rating_distribution_by_category(sample_reviews):
    res = compute_rating_distribution_by_category(sample_reviews)
    assert res["review_count"].sum() == 4
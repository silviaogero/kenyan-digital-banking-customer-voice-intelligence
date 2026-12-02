"""Tests for the EDA modules in src/analysis and the scripts that use them."""

import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
import pytest

from src.analysis import eda_plots, eda_prep, eda_tables, tableau_exports, term_analysis


@pytest.fixture
def reviews():
    frame = pd.DataFrame({
        "reviewId": [f"r{i}" for i in range(8)],
        "content": ["app keeps crashing", "cannot login", "okay app", "easy and fast",
                    "great service", "very easy", "slow and poor", "fine"],
        "content_emoji_text": ["x"] * 8,
        "score": [1, 2, 3, 4, 5, 5, 1, 3],
        "thumbsUpCount": 0,
        "at": pd.date_range("2025-01-05", periods=8, freq="20D").astype(str),
        "replyContent": None, "repliedAt": None, "appVersion": "1.0",
        "app_name": ["Equity Mobile"] * 4 + ["KCB Mobile"] * 4,
        "review_length": 20,
    })
    return frame


@pytest.fixture
def annotations():
    return pd.DataFrame({
        "reviewId": ["r0", "r1", "r3", "r6"],
        "app_name": ["Equity Mobile", "Equity Mobile", "Equity Mobile", "KCB Mobile"],
        "at": ["2025-01-05", "2025-01-25", "2025-03-06", "2025-03-06"],
        "score": [1, 2, 4, 1],
        "content": ["app keeps crashing", "cannot login", "easy and fast", "slow and poor"],
        "primary_category": ["app_performance", "login_authentication", "positive_experience", "OTHER_UNCLEAR"],
        "secondary_category": [None, None, None, None],
    })


def test_satisfaction_bands():
    assert [eda_prep.categorize_rating(s) for s in (1, 2, 3, 4, 5)] == [
        "Negative", "Negative", "Neutral", "Positive", "Positive"]


def test_prepare_review_data_adds_columns(reviews):
    out = eda_prep.prepare_review_data(reviews)
    assert {"year", "month", "year_month", "satisfaction"} <= set(out.columns)
    assert "year" not in reviews.columns  # input untouched


def test_validate_inputs_rejects_duplicates(reviews, annotations):
    dup = pd.concat([reviews, reviews.iloc[[0]]])
    with pytest.raises(ValueError):
        eda_prep.validate_inputs(dup, annotations)


def test_annotated_reviews_standardised(reviews, annotations):
    out = eda_prep.prepare_annotated_reviews(reviews, annotations)
    assert out["primary_category"].str.isupper().all()
    assert set(out["experience_group"]) == {"Reported Problem", "Positive Experience", "Other / Unclear"}


def test_rating_analysis_flags_negatives(reviews, annotations):
    q2 = eda_prep.prepare_annotated_reviews(reviews, annotations)
    q3 = eda_prep.prepare_rating_analysis(q2)
    assert q3["is_negative"].tolist() == [1, 1, 0, 1]


def test_monthly_trends_percentages_sum_to_100(reviews):
    trends = eda_tables.compute_monthly_trends(eda_prep.prepare_review_data(reviews))
    total = trends[["negative_percentage", "neutral_percentage", "positive_percentage"]].sum(axis=1)
    assert np.allclose(total, 100)


def test_all_exports_match_expected_schema(reviews, annotations):
    exports = tableau_exports.build_all_exports(reviews, annotations)
    tableau_exports.validate_exports(exports)


def test_validate_exports_catches_bad_schema(reviews, annotations):
    exports = tableau_exports.build_all_exports(reviews, annotations)
    exports["eda_q2_category_by_app_summary.csv"] = exports["eda_q2_category_by_app_summary.csv"].iloc[:, :3]
    with pytest.raises(ValueError):
        tableau_exports.validate_exports(exports)


def test_save_exports_writes_only_to_given_folder(tmp_path, reviews, annotations):
    exports = tableau_exports.build_all_exports(reviews, annotations)
    paths = tableau_exports.save_exports(exports, tmp_path)
    assert len(paths) == 6 and all(p.parent == tmp_path and p.exists() for p in paths)


def test_tfidf_scores_and_top_terms():
    texts = ["app keeps crashing", "app keeps freezing", "login failed again", "", None]
    scores = term_analysis.compute_tfidf_scores(texts)
    assert scores and all(v > 0 for v in scores.values())
    top = term_analysis.top_terms(scores, n=3)
    assert len(top) == 3 and top["tfidf"].is_monotonic_increasing  # best term last, for barh


def test_empty_text_gives_no_terms():
    assert term_analysis.compute_tfidf_scores(["", "   "]) == {}


def test_slugify_matches_file_names():
    assert term_analysis.slugify("MCo-opCash") == "mco_opcash"
    assert term_analysis.slugify("OTHER / UNCLEAR") == "other_unclear"


def test_complaint_texts_drop_positive_experience(annotations, reviews):
    ann = annotations.assign(primary_category=["APP_PERFORMANCE", "LOGIN_AUTHENTICATION",
                                               "POSITIVE_EXPERIENCE", "OTHER_UNCLEAR"])
    out, col = term_analysis.build_complaint_texts(ann, reviews)
    assert col == "primary_category" and "POSITIVE_EXPERIENCE" not in set(out[col])


def test_plots_run_without_display(reviews, annotations):
    data = eda_prep.prepare_review_data(reviews)
    fig = eda_plots.plot_monthly_lines(eda_tables.compute_monthly_average_rating(data),
                                       "average_rating", "t", "y", show=False)
    assert fig is not None
    eda_plots.plt.close("all")

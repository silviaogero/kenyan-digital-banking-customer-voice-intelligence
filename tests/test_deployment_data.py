"""Tests for the deployment data helpers. Run from the project root:

    python -m pytest tests/test_deployment_data.py
"""

import pandas as pd
import pytest

from src.deployment.data import load_deployment_data
from src.deployment.prepare import build_labels, clean_reviews, run_checks, to_canonical
from src.deployment.schema import (
    CATEGORIES,
    PREDICTION_COLUMNS,
    REVIEW_COLUMNS,
    mask_personal_info,
    parse_rating,
    parse_review_date,
    prepare_review_text,
    probability_column,
    standardise_app_name,
    validate_new_review,
    validate_upload,
)


def test_app_names_are_standardised():
    assert standardise_app_name("ke.co.equitygroup.equitymobile") == "Equity Mobile"
    assert standardise_app_name(" KCB Mobile ") == "KCB Mobile"
    assert standardise_app_name("com.mcoopcash.retail") == "MCo-opCash Retail"
    assert standardise_app_name("MCo-opCash Retail") == "MCo-opCash Retail"
    assert standardise_app_name("CoopOnline") is None
    assert standardise_app_name(None) is None


def test_personal_info_is_masked_and_text_is_tidied():
    assert "[PHONE]" in mask_personal_info("call 0712 345 678 now")
    assert "[PHONE]" in mask_personal_info("+254712345678")
    assert "[EMAIL]" in mask_personal_info("me@example.com")
    assert "[NUMBER]" in mask_personal_info("account 123456789012")
    assert prepare_review_text("  good app \n 😀 &amp; fast ") == "good app 😀 & fast"
    assert prepare_review_text(None) == ""
    assert prepare_review_text("   ") == ""


def test_rating_and_date_parsing():
    assert parse_rating("5") == 5 and parse_rating(3.0) == 3
    assert parse_rating("0") is None and parse_rating("6") is None
    assert parse_rating("abc") is None and parse_rating(None) is None
    assert parse_rating(float("nan")) is None and parse_rating("4.5") is None
    assert parse_review_date("2026-11-12 08:30:00") == "2026-11-12"
    assert parse_review_date("not a date") is None


def test_new_review_validation():
    record, errors = validate_new_review("Login keeps failing", "KCB Mobile")
    assert errors == [] and list(record) == REVIEW_COLUMNS
    assert record["app_name"] == "KCB Mobile" and record["rating"] is None
    assert record["review_id"].startswith("new_")

    record, errors = validate_new_review("  ", "Unknown bank", rating=9, review_date="x")
    assert record is None and len(errors) == 4


def test_upload_accepts_valid_rows_and_rejects_the_rest():
    upload = pd.DataFrame({
        "Review_Text": ["good app", "", "slow", "again"],
        "App_Name": ["Equity Mobile", "Equity Mobile", "nobank", "KCB Mobile"],
        "review_id": ["a", "b", "c", "a"],
    })
    accepted, rejected = validate_upload(upload)
    assert list(accepted["review_id"]) == ["a"]
    assert list(rejected["row"]) == [2, 3, 4]
    assert "duplicate review_id" in rejected.loc[rejected["row"] == 4, "error"].iloc[0]

    with pytest.raises(ValueError):
        validate_upload(pd.DataFrame({"review_text": ["x"]}))


def test_prediction_schema_has_one_probability_column_per_category():
    assert probability_column("OTHER / UNCLEAR") == "prob_OTHER_UNCLEAR"
    assert len(PREDICTION_COLUMNS) == 3 + len(CATEGORIES) + 2
    assert PREDICTION_COLUMNS[:3] == ["review_id", "predicted_category", "confidence"]


def _source():
    return pd.DataFrame({
        "reviewId": ["1", "2", "3", "3", "4", "5", "6", "7", "8"],
        "content": ["good", "app &amp; slow", "ok", "dup id", "", "bad rating", "bad date", "x", "same text"],
        "score": ["5", "1", "4", "4", "3", "9", "3", "2", "5"],
        "at": ["2026-01-01 10:00:00", "2026-01-02 10:00:00", "2026-01-03 10:00:00", "2026-01-03 10:00:00",
               "2026-01-04 10:00:00", "2026-01-05 10:00:00", "not a date", "2026-01-07 10:00:00",
               "2026-01-08 10:00:00"],
        "app_name": ["Equity Mobile", "ke.co.equitygroup.equitymobile", "com.kcb.mobilebanking.android.mbp",
                     "KCB Mobile", "KCB Mobile", "KCB Mobile", "KCB Mobile", "MyBank", "com.mcoopcash.retail"],
        "userName": ["secret"] * 9,
    })


def test_cleaning_rejects_invalid_records_and_keeps_the_rest():
    clean, rejected = clean_reviews(to_canonical(_source()))
    assert list(clean.columns) == REVIEW_COLUMNS
    assert set(clean["review_id"]) == {"1", "2", "3", "8"}
    assert set(rejected["review_id"]) == {"3", "4", "5", "6", "7"}
    reasons = dict(zip(rejected["review_id"], rejected["reject_reason"]))
    assert "empty review_text" in reasons["4"]
    assert "invalid rating" in reasons["5"]
    assert "invalid review_date" in reasons["6"]
    assert "unrecognised app_name" in reasons["7"]
    assert clean.loc[clean["review_id"] == "2", "review_text"].iloc[0] == "app & slow"
    assert "userName" not in clean.columns and clean["rating"].dtype.kind == "i"


def test_missing_source_column_gives_a_clear_error():
    with pytest.raises(ValueError, match="review_text"):
        to_canonical(_source().drop(columns=["content"]))


def test_checks_pass_on_good_data_and_fail_on_bad_data():
    source = _source()
    clean, _ = clean_reviews(to_canonical(source))
    clean.loc[len(clean)] = ["9", "KCB Mobile", "fine", 5, "2026-01-09"]
    labelled = pd.DataFrame({"reviewId": ["1", "2"], "primary_category": ["POSITIVE_EXPERIENCE", "APP_PERFORMANCE"]})
    labels = build_labels(labelled)
    checks = run_checks(clean, labels, today="2026-12-01")
    assert checks["passed"].all(), checks[~checks["passed"]]

    bad_labels = build_labels(pd.DataFrame({"reviewId": ["1", "404"], "primary_category": ["NONSENSE", "APP_PERFORMANCE"]}))
    failed = run_checks(clean, bad_labels, today="2026-12-01")
    assert (~failed["passed"]).sum() == 2


def test_human_labels_win_over_predictions(tmp_path):
    pd.DataFrame({
        "review_id": ["a", "b", "c"],
        "app_name": ["Equity Mobile", "KCB Mobile", "MCo-opCash Retail"],
        "review_text": ["x", "y", "z"],
        "rating": [5, 1, 3],
        "review_date": ["2026-01-01", "2026-01-02", "2026-01-03"],
    }).to_csv(tmp_path / "historical_reviews.csv", index=False)
    pd.DataFrame({"review_id": ["a"], "category": ["POSITIVE_EXPERIENCE"], "label_source": ["x"]}).to_csv(
        tmp_path / "human_labels.csv", index=False)

    without_predictions = load_deployment_data(tmp_path)
    assert list(without_predictions["category_source"]) == ["human_annotated", "unlabelled", "unlabelled"]

    pd.DataFrame({
        "review_id": ["a", "b"],
        "predicted_category": ["APP_PERFORMANCE", "LOGIN_AUTHENTICATION"],
        "confidence": [0.9, 0.7],
    }).to_csv(tmp_path / "model_predictions.csv", index=False)
    loaded = load_deployment_data(tmp_path).set_index("review_id")
    assert loaded.loc["a", "category"] == "POSITIVE_EXPERIENCE"
    assert loaded.loc["a", "category_source"] == "human_annotated" and pd.isna(loaded.loc["a", "confidence"])
    assert loaded.loc["b", "category"] == "LOGIN_AUTHENTICATION"
    assert loaded.loc["b", "category_source"] == "model_prediction" and loaded.loc["b", "confidence"] == 0.7
    assert loaded.loc["c", "category_source"] == "unlabelled"


def test_rating_sentiment_and_score_labels():
    from src.deployment.sentiment import label_from_score, rating_sentiment

    assert [rating_sentiment(r) for r in (1, 2, 3, 4, 5)] == [
        "negative", "negative", "neutral", "positive", "positive"
    ]
    assert rating_sentiment(float("nan")) is None
    assert label_from_score(0.05) == "positive"
    assert label_from_score(-0.05) == "negative"
    assert label_from_score(0.0) == "neutral"


def test_build_sentiment_without_text_and_loader_merge(tmp_path):
    import pandas as pd

    from src.deployment.data import load_deployment_data
    from src.deployment.sentiment import build_sentiment

    reviews = pd.DataFrame({
        "review_id": ["a", "b"], "app_name": ["Equity Mobile", "KCB Mobile"],
        "review_text": ["good", "bad"], "rating": [5, 1],
        "review_date": ["2026-01-01", "2026-01-02"],
    })
    reviews.to_csv(tmp_path / "historical_reviews.csv", index=False)
    pd.DataFrame({"review_id": ["a"], "category": ["POSITIVE_EXPERIENCE"],
                  "label_source": ["x"]}).to_csv(tmp_path / "human_labels.csv", index=False)
    build_sentiment(reviews, include_text=False).to_csv(
        tmp_path / "review_sentiment.csv", index=False)

    data = load_deployment_data(tmp_path).set_index("review_id")
    assert data.loc["a", "sentiment_rating"] == "positive"
    assert data.loc["b", "sentiment_rating"] == "negative"


def _fake_artifact():
    import numpy as np
    from sklearn.linear_model import LogisticRegression

    from src.deployment.schema import CATEGORIES

    rng = np.random.default_rng(0)
    X = rng.normal(size=(70, 4)) + np.repeat(np.eye(7, 4) * 3, 10, axis=0)
    y = np.repeat(CATEGORIES, 10)
    return {"model": LogisticRegression(max_iter=500).fit(X, y), "labels": CATEGORIES, "name": "fake"}


def _fake_encode(texts):
    import numpy as np

    return np.array([[len(str(t)) % 5, len(str(t)) % 3, 1.0, 0.0] for t in texts])


def test_predictions_follow_the_schema_and_skip_labelled_reviews():
    import pandas as pd

    from src.deployment.predict import check_predictions, predict_reviews, select_unlabelled
    from src.deployment.schema import PREDICTION_COLUMNS

    reviews = pd.DataFrame({
        "review_id": ["a", "b", "c"], "review_text": ["good", "app is slow", "cannot login"],
    })
    labels = pd.DataFrame({"review_id": ["b"], "category": ["APP_PERFORMANCE"], "label_source": ["x"]})
    todo = select_unlabelled(reviews, labels)
    assert list(todo["review_id"]) == ["a", "c"]

    predictions = predict_reviews(todo, _fake_artifact(), encode=_fake_encode, predicted_at="2026-01-01T00:00:00Z")
    assert list(predictions.columns) == PREDICTION_COLUMNS
    assert check_predictions(predictions, todo["review_id"]) == []
    assert (predictions["confidence"] >= 1 / 7).all()

    broken = predictions.copy()
    broken["predicted_category"] = "FEES_CHARGES"
    assert any("7 categories" in problem for problem in check_predictions(broken, todo["review_id"]))
    assert any("exactly the unlabelled" in p for p in check_predictions(predictions.iloc[:1], todo["review_id"]))


def test_build_metrics_values_and_shapes():
    from src.deployment.metrics import build_metrics

    labels = ["A", "B", "C"]
    actual = ["A", "A", "B", "B", "C", "C", "A", "B"]
    predicted = ["A", "A", "B", "C", "C", "C", "B", "B"]
    metrics = build_metrics(actual, predicted, labels, "demo", n_boot=200)

    assert metrics["test_size"] == 8
    assert abs(metrics["summary"]["accuracy"] - 6 / 8) < 1e-9
    low, high = metrics["macro_f1_95_interval"]
    assert low <= metrics["summary"]["macro_f1"] <= high or low <= high
    assert metrics["per_class"]["A"]["support"] == 3
    assert metrics["confusion_matrix"]["counts"][0] == [2, 1, 0]
    assert sum(sum(row) for row in metrics["confusion_matrix"]["counts"]) == 8


def test_common_window_helpers():
    import pandas as pd

    from src.deployment.data import common_window, filter_common_window

    data = pd.DataFrame({
        "app_name": ["A", "A", "A", "B", "B", "B"],
        "review_date": pd.to_datetime([
            "2025-01-01", "2025-06-01", "2025-12-31", "2025-03-01", "2025-06-15", "2025-09-30",
        ]),
    })
    start, end = common_window(data)
    assert (str(start.date()), str(end.date())) == ("2025-03-01", "2025-09-30")

    kept = filter_common_window(data, "2025-03-01", "2025-09-30")
    assert len(kept) == 4
    assert kept["review_date"].min() >= pd.Timestamp("2025-03-01")
    assert kept["review_date"].max() <= pd.Timestamp("2025-09-30")
    assert set(kept["app_name"]) == {"A", "B"}
    assert len(data) == 6  # the input is not changed


def test_upload_accepts_a_raw_google_play_export():
    raw = pd.DataFrame({
        "reviewId": ["r1", "r2"],
        "userName": ["Jane Doe", "John Doe"],
        "content": ["Login keeps failing", "Great app"],
        "score": [1, 5],
        "at": ["2026-11-12 14:38:32", "2026-11-12 14:13:29"],
        "app_name": ["Equity Mobile", "KCB Mobile"],
    })
    accepted, rejected = validate_upload(raw)
    assert rejected.empty
    assert list(accepted.columns) == REVIEW_COLUMNS
    assert list(accepted["rating"]) == [1, 5] and list(accepted["review_date"]) == ["2026-11-12"] * 2
    renamed = {m["from"]: m["to"] for m in accepted.attrs["column_mapping"]}
    assert renamed == {"content": "review_text", "score": "rating", "at": "review_date", "reviewid": "review_id"}


def test_upload_without_an_app_column_uses_the_chosen_app():
    raw = pd.DataFrame({"content": ["slow app"], "score": [2]})
    with pytest.raises(ValueError):
        validate_upload(raw)
    accepted, rejected = validate_upload(raw, default_app="KCB Mobile")
    assert rejected.empty and list(accepted["app_name"]) == ["KCB Mobile"]


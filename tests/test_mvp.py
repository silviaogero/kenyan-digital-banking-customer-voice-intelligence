import numpy as np
import pandas as pd
import pytest

from src.mvp import pipeline as m


def toy():
    rows = []
    for i in range(8):
        rows += [("good app, easy to use %d" % i, "POSITIVE_EXPERIENCE"),
                 ("app keeps crashing and slow %d" % i, "APP_PERFORMANCE"),
                 ("cannot login password %d" % i, "LOGIN_AUTHENTICATION")]
    df = pd.DataFrame(rows, columns=["content", "primary_category"])
    df["reviewId"] = [f"r{i}" for i in range(len(df))]
    df["app_name"] = ["Equity Mobile", "KCB Mobile", "MCo-opCash"] * 8
    return df


def test_loader_rejects_tab_delimited_file(tmp_path):
    path = tmp_path / "mvp.csv"
    toy().to_csv(path, sep="\t", index=False)
    with pytest.raises(ValueError, match="tab-delimited"):
        m.load_mvp_dataset(path)


def test_loader_rejects_unlabelled_rows(tmp_path):
    path = tmp_path / "mvp.csv"
    df = toy()
    df.loc[0, "primary_category"] = None
    df.to_csv(path, index=False, encoding="utf-8-sig")
    with pytest.raises(ValueError, match="no label"):
        m.load_mvp_dataset(path)


def test_loader_accepts_valid_file(tmp_path):
    path = tmp_path / "mvp.csv"
    toy().to_csv(path, index=False, encoding="utf-8-sig")
    assert len(m.load_mvp_dataset(path)) == 24


from sklearn.base import BaseEstimator, ClassifierMixin

SEEN_IN_TRAINING = []


class RecordingClassifier(BaseEstimator, ClassifierMixin):
    """Remembers which texts it was trained on, so the test can check for leakage."""

    def fit(self, X, y):
        SEEN_IN_TRAINING.append(set(X))
        return self

    def predict(self, X):
        return np.array(["APP_PERFORMANCE"] * len(X), dtype=object)


def test_duplicate_text_never_in_both_train_and_test():
    SEEN_IN_TRAINING.clear()
    texts = np.array(["good", "Good", "bad", "slow app"], dtype=object)
    groups = m.review_groups(pd.DataFrame({"content": texts}))
    labels = np.array(["POSITIVE_EXPERIENCE"] * 2 + ["APP_PERFORMANCE"] * 2, dtype=object)
    m.leave_one_group_out_predictions(RecordingClassifier(), texts, labels, groups)
    assert len(SEEN_IN_TRAINING) == 3  # three groups: 'good'/'Good', 'bad', 'slow app'
    for train in SEEN_IN_TRAINING:
        assert len({"good", "Good"} & train) in (0, 2)  # both copies are held out together


def test_score_uses_only_categories_present():
    actual = np.array(["POSITIVE_EXPERIENCE"] * 3 + ["APP_PERFORMANCE"])
    always_positive = np.array(["POSITIVE_EXPERIENCE"] * 4)
    scores = m.score_predictions(actual, always_positive)
    assert scores["accuracy"] == 0.75
    assert scores["macro_f1"] == pytest.approx((0.857142857 + 0) / 2, abs=1e-6)


def test_experiment_beats_majority_on_easy_data():
    result = m.run_mvp_experiment(toy(), n_resamples=50)
    table = result["results"].set_index("model")
    assert table.loc[m.B1, "macro_f1"] > table.loc[m.B0, "macro_f1"]
    assert result["confusion"].to_numpy().sum() == 24
    assert len(result["predictions"]) == 24


def test_bootstrap_is_reproducible_and_ordered():
    actual = np.array(["POSITIVE_EXPERIENCE", "APP_PERFORMANCE"] * 10)
    low1, high1 = m.bootstrap_macro_f1(actual, actual, np.arange(20), 100)
    low2, high2 = m.bootstrap_macro_f1(actual, actual, np.arange(20), 100)
    assert (low1, high1) == (low2, high2) and low1 <= high1


def test_predict_review_ranks_probabilities():
    model = m.train_mvp_model(toy())
    result = m.predict_review(model, "the app keeps crashing")
    assert result["category"] == "APP_PERFORMANCE"
    assert len(result["top"]) == 3 and result["top"][0][1] >= result["top"][1][1]
    assert sum(result["all"].values()) == pytest.approx(1.0)


def test_predict_review_rejects_empty_text():
    with pytest.raises(ValueError):
        m.predict_review(m.train_mvp_model(toy()), "   ")


def test_save_and_load_roundtrip(tmp_path):
    data = toy()
    path = m.save_mvp_model(m.train_mvp_model(data), data, tmp_path / "mvp.joblib")
    assert m.predict_review(m.load_mvp_model(path), "cannot login")["category"] == "LOGIN_AUTHENTICATION"

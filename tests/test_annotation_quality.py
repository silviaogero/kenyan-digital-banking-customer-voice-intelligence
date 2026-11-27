import pandas as pd
import pytest

from src.annotation import quality as q
from src.config import NO_SECONDARY


def pair(labels_a, labels_b, sec_a=None, sec_b=None):
    n = len(labels_a)
    base = {"reviewId": [f"r{i}" for i in range(n)], "app_name": ["Equity Mobile"] * n,
            "content": [f"text {i}" for i in range(n)]}
    a = pd.DataFrame({**base, q.PRIMARY: labels_a, q.SECONDARY: sec_a or [None] * n})
    b = pd.DataFrame({**base, q.PRIMARY: labels_b, q.SECONDARY: sec_b or [None] * n})
    return a, b


def test_perfect_agreement_gives_kappa_one():
    labels = ["POSITIVE_EXPERIENCE", "APP_PERFORMANCE", "LOGIN_AUTHENTICATION", "POSITIVE_EXPERIENCE"]
    s = q.agreement_summary(labels, labels)
    assert s["percent_agreement"] == 100.0 and s["kappa"] == 1.0


def test_known_kappa_value():
    # 2x2 textbook case: 20 agree yes, 5 A-yes/B-no, 10 A-no/B-yes, 15 agree no  -> kappa = 0.4
    a = ["yes"] * 25 + ["no"] * 25
    b = ["yes"] * 20 + ["no"] * 5 + ["yes"] * 10 + ["no"] * 15
    s = q.agreement_summary(a, b)
    assert s["percent_agreement"] == 70.0
    assert s["kappa"] == pytest.approx(0.4, abs=0.001)
    assert s["chance_agreement_percent"] == pytest.approx(50.0, abs=0.01)


def test_kappa_interval_contains_the_estimate():
    a = ["x", "y"] * 30
    b = ["x", "y"] * 24 + ["y", "x"] * 6
    low, high = q.kappa_confidence_interval(a, b, n_boot=500)
    assert low <= q.agreement_summary(a, b)["kappa"] <= high


@pytest.mark.parametrize("kappa,label", [(-0.1, "poor (worse than chance)"), (0.15, "slight"), (0.35, "fair"),
                                         (0.536, "moderate"), (0.804, "substantial"), (0.85, "almost perfect")])
def test_kappa_interpretation(kappa, label):
    assert q.interpret_kappa(kappa) == label


def test_validation_passes_for_a_clean_pair_and_fails_for_mismatches():
    a, b = pair(["APP_PERFORMANCE", "POSITIVE_EXPERIENCE"], ["APP_PERFORMANCE", "POSITIVE_EXPERIENCE"])
    assert (q.validate_pair(a, b, expected_per_app=None)["result"] == "PASS").all()
    b2 = b.iloc[:1]
    assert (q.validate_pair(a, b2, expected_per_app=None)["result"] == "FAIL").any()
    b3 = b.copy(); b3.loc[0, q.PRIMARY] = "NOT_A_CATEGORY"
    assert (q.validate_pair(a, b3, expected_per_app=None)["result"] == "FAIL").any()
    b4 = b.copy(); b4.loc[0, "content"] = "changed"
    assert (q.validate_pair(a, b4, expected_per_app=None)["result"] == "FAIL").any()


def test_blank_secondary_is_filled_and_both_blank_is_excluded_from_the_second_figure():
    a, b = pair(["APP_PERFORMANCE"] * 4, ["APP_PERFORMANCE"] * 4,
                sec_a=[None, None, "LOGIN_AUTHENTICATION", "CUSTOMER_SUPPORT"],
                sec_b=[None, None, "LOGIN_AUTHENTICATION", None])
    s = q.compare_secondary(a, b)
    assert (s[f"{q.SECONDARY}_A"] == NO_SECONDARY).sum() == 2
    out = q.secondary_summary(s)
    assert out["percent_agreement"] == 75.0
    assert out["both_left_blank"] == 2 and out["reviews_with_any_secondary"] == 2
    assert out["percent_agreement_among_those"] == 50.0


def test_disagreement_log_has_blank_resolution_columns():
    a, b = pair(["APP_PERFORMANCE", "POSITIVE_EXPERIENCE"], ["LOGIN_AUTHENTICATION", "POSITIVE_EXPERIENCE"])
    log = q.build_primary_log(q.merge_primary(a, b))
    assert len(log) == 1 and (log["final_category"] == "").all()


def test_write_log_never_destroys_resolved_decisions(tmp_path):
    path = tmp_path / "log.xlsx"
    pd.DataFrame({"reviewId": ["r1"], "final_category": ["APP_PERFORMANCE"]}).to_excel(path, index=False)
    new = pd.DataFrame({"reviewId": ["r1"], "final_category": [""]})
    assert "kept" in q.write_log(new, path, "final_category")                 # default: leave it alone
    with pytest.raises(PermissionError):
        q.write_log(new, path, "final_category", overwrite=True)               # overwrite still refused
    assert pd.read_excel(path)["final_category"].iloc[0] == "APP_PERFORMANCE"
    assert "written" in q.write_log(new, tmp_path / "fresh.xlsx", "final_category")


def test_resolution_summary_counts_who_was_sided_with():
    log = pd.DataFrame({
        f"{q.PRIMARY}_A": ["X", "X", "X", "X"], f"{q.PRIMARY}_B": ["Y", "Y", "Y", "Y"],
        "final_category": ["X", "Y", "OTHER / UNCLEAR", ""]})
    out = q.resolution_summary(log)
    assert (out["final_equals_A"], out["final_equals_B"], out["final_is_a_third_label"], out["unresolved"]) == (1, 1, 1, 1)


def test_pairs_ignore_direction():
    a, b = pair(["APP_PERFORMANCE", "OTHER / UNCLEAR"], ["OTHER / UNCLEAR", "APP_PERFORMANCE"])
    patterns = q.disagreement_patterns(q.merge_primary(a, b))
    assert len(patterns) == 1 and patterns["reviews"].iloc[0] == 2

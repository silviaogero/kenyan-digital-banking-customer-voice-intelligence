import pandas as pd
import pytest

from src.annotation import reconciliation as r
from src.annotation import sampling as s


def reviews(n_per_app=50):
    rows = []
    for app in ["Equity Mobile", "KCB Mobile", "MCo-opCash"]:
        for i in range(n_per_app):
            rows.append({"reviewId": f"{app}-{i}", "app_name": app, "at": "2025-01-01",
                         "score": [5, 5, 5, 4, 1, 2][i % 6], "content": f"text {i}"})
    return pd.DataFrame(rows)


def test_quotas_sum_and_proportional():
    q = s.allocate_quotas(pd.Series({1: 10, 5: 60, 3: 30}), 10)
    assert q.sum() == 10 and q[5] == 6 and q[3] == 3 and q[1] == 1


def test_quotas_sum_with_remainders():
    assert s.allocate_quotas(pd.Series({1: 7, 2: 7, 3: 7}), 10).sum() == 10


def test_draw_is_deterministic_and_balanced():
    a, b = s.draw_sample(reviews(), 20), s.draw_sample(reviews(), 20)
    assert list(a["reviewId"]) == list(b["reviewId"])
    assert (a["app_name"].value_counts() == 20).all() and a["reviewId"].is_unique


def test_draw_rejects_small_app():
    with pytest.raises(ValueError):
        s.draw_sample(reviews(10), 20)


def test_write_if_missing_never_overwrites(tmp_path):
    path = tmp_path / "x.csv"
    s.write_if_missing(pd.DataFrame({"a": [1]}), path)
    msg = s.write_if_missing(pd.DataFrame({"a": [2]}), path)
    assert "NOT overwritten" in msg and pd.read_csv(path)["a"][0] == 1


def pair(a_sec, b_sec, a_pri="LOGIN_ACCESS_ISSUES", b_pri="LOGIN_ACCESS_ISSUES"):
    a = pd.DataFrame({"reviewId": ["1"], "primary_category": [a_pri], "secondary_category": [a_sec]})
    b = pd.DataFrame({"reviewId": ["1"], "primary_category": [b_pri], "secondary_category": [b_sec]})
    return r.compare_annotators(a, b)


def empty_logs():
    return (pd.DataFrame(columns=["reviewId", "final_category"]),
            pd.DataFrame(columns=["reviewId", "final_secondary_category"]))


def test_no_secondary_agreement_is_not_unresolved():
    out = r.build_reconciliation(pair(None, "NO_SECONDARY_CATEGORY"), *empty_logs())
    assert out["secondary_status"][0] == "Annotators agreed" and pd.isna(out["final_secondary"][0])


def test_unresolved_disagreement_raises():
    with pytest.raises(ValueError):
        r.build_reconciliation(pair(None, None, "LOGIN_ACCESS_ISSUES", "OTHER / UNCLEAR"), *empty_logs())


def test_group_resolution_used():
    plog = pd.DataFrame({"reviewId": ["1"], "final_category": ["OTHER / UNCLEAR"]})
    out = r.build_reconciliation(pair(None, None, "LOGIN_ACCESS_ISSUES", "OTHER / UNCLEAR"),
                                 plog, empty_logs()[1])
    assert out["final_primary"][0] == "OTHER / UNCLEAR" and out["primary_status"][0] == "Group resolution"


def test_consolidation_idempotent():
    t = pd.DataFrame({"primary_category": ["FEES_CHARGES", "LOGIN_ACCESS_ISSUES"], "secondary_category": ["FEES_CHARGES", None]})
    once, counts = r.consolidate_categories(t)
    twice, counts2 = r.consolidate_categories(once)
    assert counts == {"primary": 1, "secondary": 1} and counts2 == {"primary": 0, "secondary": 0}
    assert once.equals(twice) and (once["primary_category"] != "FEES_CHARGES").all()


def test_verify_catches_leftover_fees():
    master = pd.DataFrame({"reviewId": ["1"], "content": ["x"], "primary_category": ["LOGIN_ACCESS_ISSUES"], "secondary_category": [None]})
    rec = master.assign(primary_category="FEES_CHARGES")
    recon = pd.DataFrame({"reviewId": ["1"], "final_primary": ["LOGIN_ACCESS_ISSUES"], "final_secondary": [None],
                          "primary_status": ["Annotators agreed"], "secondary_status": ["Annotators agreed"]})
    out = r.verify_reconciled(rec, master, recon, loaded=True)
    assert out.set_index("check").loc["No standalone FEES_CHARGES labels remain", "result"] == "FAIL"


def test_export_atomic_and_skips_unchanged(tmp_path):
    t = pd.DataFrame({"reviewId": ["1", "2"], "primary_category": ["OTHER / UNCLEAR", "POSITIVE_EXPERIENCE"], "secondary_category": [None, None]})
    path = tmp_path / "rec.xlsx"
    assert r.export_reconciled(t, path, 2).startswith("created")
    assert r.export_reconciled(t, path, 2).startswith("unchanged")
    assert not list(tmp_path.glob("reconciled_temp_*"))
    with pytest.raises(ValueError):
        r.export_reconciled(t.iloc[:1], path, 2)


def test_label_changes_ignore_fees_merge_and_split_scope():
    m = pd.DataFrame({"reviewId": ["1", "2", "3"], "primary_category": ["FEES_CHARGES", "OTHER / UNCLEAR", "OTHER / UNCLEAR"],
                      "secondary_category": [None, None, None]})
    rec = pd.DataFrame({"reviewId": ["1", "2", "3"], "primary_category": ["TRANSACTION_ISSUES", "LOGIN_ACCESS_ISSUES", "OTHER / UNCLEAR"],
                        "secondary_category": [None, None, None]})
    ch = r.label_changes(m, rec, qa_ids=["2"])
    assert list(ch["reviewId"]) == ["2"] and ch["scope"][0].startswith("quality")

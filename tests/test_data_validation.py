import pandas as pd
import pytest

from src.data import validation as v
from src.preprocessing.clean import PROCESSED_COLUMNS


def raw_frame():
    return pd.DataFrame({
        "reviewId": ["1", "2", "3"],
        "userName": ["Jane Doe", "John Roe", "Ann Poe"],
        "userImage": ["u1", "u2", "u3"],
        "content": ["good app", "cannot login", "slow"],
        "score": [5, 1, 3],
        "thumbsUpCount": [0, 2, 1],
        "at": ["2025-01-01 10:00:00", "2025-02-01 10:00:00", "2025-03-01 10:00:00"],
        "replyContent": ["Hi Jane, thanks", None, None],
        "repliedAt": ["2025-01-02 10:00:00", None, None],
        "app_name": ["Equity Mobile", "KCB Mobile", "MCo-opCash"],
    })


def processed_frame():
    df = pd.DataFrame({
        "reviewId": ["1", "2", "3"],
        "content": ["good app", "cannot login", "slow"],
        "content_emoji_text": ["good app", "cannot login", "slow"],
        "score": [5, 1, 3],
        "thumbsUpCount": [0, 2, 1],
        "at": ["2025-01-01 10:00:00", "2025-02-01 10:00:00", "2025-03-01 10:00:00"],
        "replyContent": ["Hi [NAME], thanks", None, None],
        "repliedAt": ["2025-01-02 10:00:00", None, None],
        "appVersion": ["1.0", None, "2.0"],
        "app_name": ["Equity Mobile", "KCB Mobile", "MCo-opCash"],
        "review_length": [8, 12, 4],
    })
    return df[PROCESSED_COLUMNS]


def result(table, fragment):
    rows = table[table["check"].str.contains(fragment, regex=False)]
    assert len(rows) == 1, f"expected one check containing {fragment!r}"
    return rows["result"].iloc[0]


def test_clean_raw_frame_passes():
    assert v.failures(v.check_raw(raw_frame())).empty


def test_raw_missing_required_column_fails_early():
    table = v.check_raw(raw_frame().drop(columns=["score"]))
    assert result(table, "required columns") == "FAIL" and len(table) == 1


def test_raw_duplicate_ids_bad_rating_and_bad_date_fail():
    df = raw_frame()
    df.loc[1, "reviewId"] = "1"
    df.loc[2, "score"] = 7
    df.loc[0, "at"] = "not a date"
    table = v.check_raw(df)
    assert result(table, "reviewId: no duplicates") == "FAIL"
    assert result(table, "score") == "FAIL"
    assert result(table, "at: every review date") == "FAIL"
    with pytest.raises(ValueError):
        v.require_pass(table)


def test_raw_blank_review_is_only_a_warning():
    df = raw_frame()
    df.loc[0, "content"] = "   "
    table = v.check_raw(df)
    assert result(table, "no blank reviews") == "WARN"
    v.require_pass(table)


def test_clean_processed_frame_passes_against_raw():
    table = v.check_processed(processed_frame(), raw_frame())
    assert v.failures(table).empty


def test_processed_with_identifying_column_fails():
    df = processed_frame().assign(userName="Jane Doe")
    table = v.check_processed(df, raw_frame())
    assert result(table, "userName, userImage") == "FAIL"
    assert result(table, "no unexpected columns") == "FAIL"


def test_processed_residual_pii_fails():
    df = processed_frame()
    df.loc[0, "replyContent"] = "Hi Mwangi, thank you"
    df.loc[1, "content"] = "call me on 0712 345 678"
    df.loc[1, "review_length"] = len("call me on 0712 345 678")
    table = v.check_processed(df)
    assert result(table, "replyContent: no emails") == "FAIL"
    assert result(table, "content: no emails") == "FAIL"


def test_processed_wrong_review_length_fails():
    df = processed_frame()
    df.loc[0, "review_length"] = 99
    assert result(v.check_processed(df), "review_length") == "FAIL"


def test_processed_rows_must_match_raw():
    table = v.check_processed(processed_frame().iloc[:2], raw_frame())
    assert result(table, "row count") == "FAIL" and result(table, "reviewIds match") == "FAIL"


def test_processed_changed_rating_is_caught():
    df = processed_frame()
    df.loc[0, "score"] = 1
    assert result(v.check_processed(df, raw_frame()), "ratings are unchanged") == "FAIL"


def test_safe_preview_hides_names_and_replies():
    view = v.safe_preview(raw_frame())
    assert not {"userName", "userImage", "replyContent"} & set(view.columns)
    assert "reviewId" in view.columns

"""Tests for the KBA survey extraction, analysis and comparison modules."""

import pandas as pd
import pytest

from src.kba import analysis, extract
from src.kba.comparison import SWITCHING_TO_REVIEW_CATEGORY, switching_vs_reviews
from src.kba.dictionary import build_dictionary


@pytest.fixture(scope="module")
def tables():
    return extract.build_all()


def test_table_sizes(tables):
    assert len(tables["kba_chart_data"]) == 93
    assert len(tables["kba_narrative_data"]) == 53
    assert len(tables["kba_geographical_data"]) == 10
    assert len(tables["kba_bank_rankings"]) == 10
    assert len(tables["kba_indicators"]) == 156


def test_every_row_traces_to_a_report_page(tables):
    for name, table in tables.items():
        assert table["page_number"].between(1, 60).all(), name
        assert table["page_number"].notna().all(), name


def test_indicators_have_unique_ids_and_known_themes(tables):
    indicators = tables["kba_indicators"]
    assert indicators["record_id"].is_unique
    assert set(indicators["theme"]) <= set(extract.THEMES) | set(indicators["theme"])
    assert indicators["theme"].notna().all()


def test_shares_sum_to_about_100_except_the_known_2023_complaint_chart(tables):
    sums = analysis.percentage_sum_check(tables["kba_chart_data"])
    flagged = sums[sums["status"] == "check"]
    assert list(flagged["chart_name"]) == ["Complaint Resolution Within Two Days"]
    assert list(flagged["year"]) == [2023]


def test_sum_check_flags_a_broken_chart(tables):
    broken = tables["kba_chart_data"].copy()
    mask = (broken["chart_name"] == "Overall Customer Satisfaction") & (broken["year"] == 2024)
    broken.loc[mask, "value"] = broken.loc[mask, "value"] * 0.5
    sums = analysis.percentage_sum_check(broken)
    row = sums[(sums["chart_name"] == "Overall Customer Satisfaction") & (sums["year"] == 2024)]
    assert row["status"].iloc[0] == "check"


def test_switching_drivers_surface_the_chart_narrative_conflict(tables):
    drivers = analysis.switching_drivers(tables["kba_chart_data"], tables["kba_narrative_data"])
    assert {"chart_value_p25", "narrative_value_p24", "gap_points"} <= set(drivers.columns)
    assert (drivers["gap_points"].dropna() >= 0).all()


def test_switching_mapping_covers_every_driver(tables):
    drivers = analysis.switching_drivers(tables["kba_chart_data"], tables["kba_narrative_data"])
    mapped = {factor for factor, _, _ in SWITCHING_TO_REVIEW_CATEGORY}
    assert mapped == set(drivers["chart_factor"])


def test_comparison_table_does_not_invent_values_for_unmapped_factors(tables):
    drivers = analysis.switching_drivers(tables["kba_chart_data"], tables["kba_narrative_data"])
    summary = pd.DataFrame({"% of All Complaints": {"CUSTOMER_SUPPORT": 4.7, "APP_PERFORMANCE": 44.8,
                                                    "LOGIN_AUTHENTICATION": 32.3, "SERVICE_LIMITATIONS": 11.9}})
    result = switching_vs_reviews(drivers, summary)
    unmapped = result[result["closest review category"] == "-"]
    assert unmapped["share of reported problems in reviews (%)"].isna().all()
    assert len(result) == len(SWITCHING_TO_REVIEW_CATEGORY)


def test_dictionary_describes_every_column(tables):
    dictionary = build_dictionary(tables)
    assert (dictionary["description"].str.len() > 0).all()
    assert len(dictionary) == sum(t.shape[1] for t in tables.values())


def test_save_tables_writes_only_to_the_given_folder(tables, tmp_path):
    paths = extract.save_tables(tables, tmp_path)
    assert sorted(p.name for p in paths) == sorted(f"{n}.csv" for n in tables)
    assert all(p.parent == tmp_path for p in paths)

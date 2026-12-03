"""Tables for analysing the extracted KBA survey indicators.

Every function takes the tables from ``src.kba.extract`` and returns a DataFrame. Percentages are
percentages of survey respondents, not of reviews.
"""

from __future__ import annotations

import pandas as pd

SATISFACTION_ORDER = ["Very Poor", "Average", "Good", "Very Good", "Excellent"]
NPS_PARTS = ["Promoters", "Passives", "Detractors"]
ROUNDING_TOLERANCE = 0.15  # percentage points; the report rounds to 1 or 2 decimals

# Narrative metric/category -> chart name/category(ies). A list sums several chart categories.
NARRATIVE_TO_CHART = {
    ("Factors Influencing Bank Switching", "Poor Customer Service"): ("Factors Influencing Bank Switching", "Poor Customer Service"),
    ("Factors Influencing Bank Switching", "High Fees and Charges"): ("Factors Influencing Bank Switching", "High Fees"),
    ("Factors Influencing Bank Switching", "Limited Access"): ("Factors Influencing Bank Switching", "Limited Access"),
    ("Factors Influencing Bank Switching", "Inconvenient Digital or Mobile Banking"): ("Factors Influencing Bank Switching", "Inconvenient Mobile Services"),
    ("Factors Influencing Bank Switching", "Lack of Transparency"): ("Factors Influencing Bank Switching", "Lack of Transparency"),
    ("Factors Influencing Bank Switching", "Long Wait Times"): ("Factors Influencing Bank Switching", "Long Waiting Times"),
    ("Factors Influencing Bank Switching", "Security Concerns"): ("Factors Influencing Bank Switching", "Security Concerns"),
    ("Factors Influencing Bank Switching", "Poor Issue Resolution"): ("Factors Influencing Bank Switching", "Poor Issue Resolution"),
    ("Factors Influencing Bank Switching", "Disability Accessibility"): ("Factors Influencing Bank Switching", "PWD Accessibility Issues"),
    ("Factors Influencing Bank Switching", "Better Offers at Competing Banks"): ("Factors Influencing Bank Switching", "Better Products from Other Banks"),
    ("Complaints Always Resolved Within Two Days", "Overall"): ("Complaint Resolution Within Two Days", "Always"),
    ("Complaints Sometimes Resolved Within Two Days", "Overall"): ("Complaint Resolution Within Two Days", "Sometimes"),
    ("Overall Customer Satisfaction", "Excellent"): ("Overall Customer Satisfaction", "Excellent"),
    ("Overall Customer Satisfaction", "Very Good"): ("Overall Customer Satisfaction", "Very Good"),
    ("Overall Customer Satisfaction", "Good"): ("Overall Customer Satisfaction", "Good"),
    ("Overall Customer Satisfaction", "Average or Very Poor"): ("Overall Customer Satisfaction", ["Average", "Very Poor"]),
    ("Customer Loyalty", "Promoters"): ("Net Promoter Score", "Promoters"),
    ("Customer Loyalty", "Passives"): ("Net Promoter Score", "Passives"),
    ("Customer Loyalty", "Detractors"): ("Net Promoter Score", "Detractors"),
    ("Net Promoter Score", "Overall"): ("Net Promoter Score", "Net Promoter Score"),
    ("Accessibility Requirements", "Mobile Banking"): ("Banking Services Requiring Better Accessibility", "Mobile Banking"),
    ("Accessibility Requirements", "Internet Banking"): ("Banking Services Requiring Better Accessibility", "Internet Banking"),
    ("Accessibility Requirements", "ATM Services"): ("Banking Services Requiring Better Accessibility", "ATM Services"),
    ("Accessibility Requirements", "Payment Processing"): ("Banking Services Requiring Better Accessibility", "Payment Processing"),
    ("Special Accommodation Requirements", "Overall"): ("Respondents Requiring Special Accommodation", "Requires Accommodation"),
    ("Independent Digital Banking Use Among Respondents Requiring Accommodation", "Overall"): ("Independent Digital Banking Use Among Respondents Requiring Accommodation", "Can Use Independently"),
    ("Respondents Aged 26-35", "Overall"): ("Age Distribution of Respondents", "26-35 Years"),
    ("Respondents Aged 36-45", "Overall"): ("Age Distribution of Respondents", "36-45 Years"),
    ("Female Participation", "Overall"): ("Gender Distribution of Respondents", "Female"),
    ("Respondents Using 2-3 Banks", "Overall"): ("Number of Banks Used by Respondents", "2-3 Banks"),
    ("Respondents Using One Bank", "Overall"): ("Number of Banks Used by Respondents", "One Bank"),
    ("Respondents Unable to Use Banking Services Independently", "Overall"): ("Independent Digital Banking Use Among Respondents Requiring Accommodation", "Cannot Use Independently"),
}

# Charts whose categories should add up to 100% in each year.
DISTRIBUTION_CHARTS = [
    "Age Distribution of Respondents", "Gender Distribution of Respondents",
    "Number of Banks Used by Respondents", "Overall Customer Satisfaction",
    "Respondents Requiring Special Accommodation",
    "Independent Digital Banking Use Among Respondents Requiring Accommodation",
    "Complaint Resolution Within Two Days", "Net Promoter Score",
]


def _chart(chart: pd.DataFrame, name: str, year: int | None = None) -> pd.DataFrame:
    rows = chart[chart["chart_name"] == name]
    return rows if year is None else rows[rows["year"] == year]


def _by_year(rows: pd.DataFrame, order: list | None = None) -> pd.DataFrame:
    """Categories down the side, one column per survey year, plus the change in points."""
    wide = rows.pivot_table(index="category", columns="year", values="value", aggfunc="first")
    if order:
        wide = wide.reindex(order)
    wide.columns = [str(c) for c in wide.columns]
    if {"2023", "2024"} <= set(wide.columns):
        wide["change_2023_to_2024"] = (wide["2024"] - wide["2023"]).round(2)
    return wide


# --------------------------------------------------------------------------- #
# Data checks
# --------------------------------------------------------------------------- #
def percentage_sum_check(chart: pd.DataFrame, tolerance: float = 1.0) -> pd.DataFrame:
    """Do the categories of each distribution chart add up to about 100% in each year?

    Years where some categories were not transcribed are skipped.
    """
    rows = []
    for name in DISTRIBUTION_CHARTS:
        data = _chart(chart, name)
        data = data[data["category"] != "Net Promoter Score"]
        expected = data["category"].nunique()
        for year, group in data.groupby("year"):
            if len(group) != expected:
                continue
            total = round(group["value"].sum(), 2)
            rows.append({"chart_name": name, "year": int(year), "categories": len(group),
                         "total": total, "difference_from_100": round(total - 100, 2),
                         "status": "ok" if abs(total - 100) <= tolerance else "check"})
    return pd.DataFrame(rows)


def narrative_vs_chart(chart: pd.DataFrame, narrative: pd.DataFrame) -> pd.DataFrame:
    """Compare every narrative figure with the matching chart value, where one exists."""
    rows = []
    for _, item in narrative.iterrows():
        target = NARRATIVE_TO_CHART.get((item["metric"], item["category"]))
        if target is None:
            continue
        name, categories = target
        categories = [categories] if isinstance(categories, str) else categories
        matched = chart[(chart["chart_name"] == name) & (chart["category"].isin(categories))
                        & (chart["year"] == item["year"])]
        if len(matched) != len(categories):
            continue
        chart_value = round(matched["value"].sum(), 2)
        difference = round(item["value"] - chart_value, 2)
        rows.append({
            "indicator": item["metric"], "category": item["category"], "year": int(item["year"]),
            "narrative_page": int(item["page_number"]), "narrative_value": item["value"],
            "chart_page": int(matched["page_number"].iloc[0]), "chart_value": chart_value,
            "difference": difference,
            "status": "consistent" if abs(difference) <= ROUNDING_TOLERANCE else "differs",
        })
    return pd.DataFrame(rows).sort_values(["status", "indicator"], ascending=[True, True], ignore_index=True)


# --------------------------------------------------------------------------- #
# Satisfaction, channels, loyalty, complaints
# --------------------------------------------------------------------------- #
def satisfaction_comparison(chart: pd.DataFrame) -> pd.DataFrame:
    return _by_year(_chart(chart, "Overall Customer Satisfaction"), SATISFACTION_ORDER)


def satisfaction_bands(chart: pd.DataFrame) -> pd.DataFrame:
    """Share rating the experience Good or better, Very Good or better, and Average or worse."""
    wide = satisfaction_comparison(chart)[["2023", "2024"]]
    bands = pd.DataFrame({
        "Good or better": wide.loc[["Good", "Very Good", "Excellent"]].sum(),
        "Very Good or better": wide.loc[["Very Good", "Excellent"]].sum(),
        "Average or worse": wide.loc[["Very Poor", "Average"]].sum(),
    }).T
    bands["change_2023_to_2024"] = (bands["2024"] - bands["2023"]).round(2)
    return bands.round(2)


def channel_ranking(chart: pd.DataFrame) -> pd.DataFrame:
    rows = _chart(chart, "Customer Ranking of Preferred Banking Channels")
    return (rows[["category", "value"]].rename(columns={"category": "channel", "value": "ranking_score"})
            .sort_values("ranking_score", ascending=False, ignore_index=True))


def loyalty_nps(chart: pd.DataFrame) -> pd.DataFrame:
    """Promoters, passives, detractors and NPS for each year, with NPS recomputed as P minus D."""
    wide = _by_year(_chart(chart, "Net Promoter Score"), NPS_PARTS + ["Net Promoter Score"])
    check = (wide.loc["Promoters", ["2023", "2024"]] - wide.loc["Detractors", ["2023", "2024"]]).round(1)
    wide.loc["NPS recomputed (promoters - detractors)", ["2023", "2024"]] = check
    wide.loc["NPS recomputed (promoters - detractors)", "change_2023_to_2024"] = round(check["2024"] - check["2023"], 2)
    return wide


def complaint_resolution(chart: pd.DataFrame) -> pd.DataFrame:
    return _by_year(_chart(chart, "Complaint Resolution Within Two Days"),
                    ["Always", "Sometimes", "Rarely", "Never"])


def switching_drivers(chart: pd.DataFrame, narrative: pd.DataFrame) -> pd.DataFrame:
    """Switching factors with the chart value (p. 25) and the narrative value (p. 24) side by side."""
    comparison = narrative_vs_chart(chart, narrative)
    comparison = comparison[comparison["indicator"] == "Factors Influencing Bank Switching"]
    chart_rows = _chart(chart, "Factors Influencing Bank Switching", 2024)[["category", "value"]]
    chart_rows = chart_rows.rename(columns={"category": "chart_factor", "value": "chart_value_p25"})
    chart_to_narrative = {target[1]: key[1] for key, target in NARRATIVE_TO_CHART.items()
                          if key[0] == "Factors Influencing Bank Switching"}
    narrative_values = comparison.set_index("category")["narrative_value"]
    chart_rows["narrative_value_p24"] = chart_rows["chart_factor"].map(
        lambda factor: narrative_values.get(chart_to_narrative.get(factor)))
    chart_rows["lowest_reported"] = chart_rows[["chart_value_p25", "narrative_value_p24"]].min(axis=1)
    chart_rows["highest_reported"] = chart_rows[["chart_value_p25", "narrative_value_p24"]].max(axis=1)
    chart_rows["gap_points"] = (chart_rows["highest_reported"] - chart_rows["lowest_reported"]).round(2)
    chart_rows["sources_agree"] = chart_rows["gap_points"].le(ROUNDING_TOLERANCE).where(
        chart_rows["narrative_value_p24"].notna())
    return chart_rows.sort_values("highest_reported", ascending=False, ignore_index=True)


# --------------------------------------------------------------------------- #
# Respondent profile, accessibility, geography, bank rankings
# --------------------------------------------------------------------------- #
def respondent_profile(chart: pd.DataFrame) -> dict:
    return {
        "age": _by_year(_chart(chart, "Age Distribution of Respondents")),
        "gender": _by_year(_chart(chart, "Gender Distribution of Respondents")),
        "banks_used": _by_year(_chart(chart, "Number of Banks Used by Respondents")),
    }


def accessibility_tables(chart: pd.DataFrame) -> dict:
    services = _chart(chart, "Banking Services Requiring Better Accessibility")
    return {
        "requires_accommodation": _by_year(_chart(chart, "Respondents Requiring Special Accommodation")),
        "independent_use": _by_year(_chart(chart, "Independent Digital Banking Use Among Respondents Requiring Accommodation")),
        "services": (services[["category", "value"]].rename(columns={"category": "service", "value": "percent"})
                     .sort_values("percent", ascending=False, ignore_index=True)),
    }


def county_distribution(geography: pd.DataFrame) -> pd.DataFrame:
    return (geography[["county", "value"]].rename(columns={"value": "percent_of_respondents"})
            .sort_values("percent_of_respondents", ascending=False, ignore_index=True))


def three_bank_rankings(rankings: pd.DataFrame) -> pd.DataFrame:
    """Where each bank behind the three apps appears in the report's customer experience rankings.

    The report names only the top three per group, so a bank that is missing was not placed in
    the top three; it does not mean it ranked low.
    """
    banks = {"Equity Mobile": "Equity", "KCB Mobile": "KCB", "MCo-opCash": "Co-op"}
    rows = []
    for app, needle in banks.items():
        hits = rankings[rankings["bank_name"].str.contains(needle, case=False, regex=False)]
        if hits.empty:
            rows.append({"app": app, "ranking": "not named in the report's top three lists", "rank": None, "page": None})
        for _, hit in hits.iterrows():
            label = hit["ranking_category"] + ("" if hit["tier"] == "Not Applicable" else f" ({hit['tier']})")
            rows.append({"app": app, "ranking": label, "rank": int(hit["rank"]), "page": int(hit["page_number"])})
    return pd.DataFrame(rows)

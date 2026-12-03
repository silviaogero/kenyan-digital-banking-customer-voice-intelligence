"""Build the KBA survey datasets from the transcribed values and save them.

Nothing here reads or changes the source PDF. The values come from ``extracted_values``; each
row keeps its PDF page so it can be checked against the report.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import PROCESSED_DIR
from src.kba import extracted_values as values

CHART_COLUMNS = ["page_number", "chart_name", "category", "year", "value", "unit",
                 "extraction_method", "notes"]
NARRATIVE_COLUMNS = ["page_number", "metric", "category", "year", "value", "unit",
                     "source_text", "notes"]
GEOGRAPHY_COLUMNS = ["page_number", "county", "value", "unit", "source_text", "notes"]
RANKING_COLUMNS = ["page_number", "ranking_category", "tier", "rank", "bank_name", "source_text"]
INDICATOR_COLUMNS = ["record_id", "source_type", "theme", "indicator", "category", "year", "value",
                     "unit", "page_number", "extraction_method", "source_text", "notes"]

SURVEY_YEAR = 2024

# Which part of the survey each chart or narrative metric belongs to.
THEMES = {
    "Age Distribution of Respondents": "respondent profile",
    "Gender Distribution of Respondents": "respondent profile",
    "Number of Banks Used by Respondents": "respondent profile",
    "Overall Customer Satisfaction": "satisfaction",
    "Customer Ranking of Preferred Banking Channels": "digital channels",
    "Factors Influencing Bank Switching": "switching",
    "Respondents Requiring Special Accommodation": "accessibility",
    "Independent Digital Banking Use Among Respondents Requiring Accommodation": "accessibility",
    "Banking Services Requiring Better Accessibility": "accessibility",
    "Complaint Resolution Within Two Days": "complaint handling",
    "Net Promoter Score": "loyalty and NPS",
}
NARRATIVE_THEME_RULES = [
    ("Respondents Aged", "respondent profile"), ("Female Participation", "respondent profile"),
    ("Respondents Using", "respondent profile"), ("Survey Responses", "survey coverage"),
    ("Unable to Use", "accessibility"), ("Satisfaction", "satisfaction"),
    ("Positive Banking Experience", "satisfaction"), ("Importance of Banking Features", "digital channels"),
    ("Switching", "switching"), ("Accommodation", "accessibility"), ("Accessibility", "accessibility"),
    ("Complaints", "complaint handling"), ("Loyalty", "loyalty and NPS"), ("Net Promoter", "loyalty and NPS"),
]


def _flatten(pages: list, *, base: dict) -> list:
    """One dict per transcribed value, with the page (and chart details) added."""
    rows = []
    for page in pages:
        for record in page["records"]:
            row = {**base(page), **record}
            row.setdefault("notes", "")
            rows.append(row)
    return rows


def build_chart_data() -> pd.DataFrame:
    rows = _flatten(values.CHART_PAGES, base=lambda p: {
        "page_number": p["page"], "chart_name": p["chart_name"], "unit": p["unit"],
        "extraction_method": p["extraction_method"]})
    return pd.DataFrame(rows, columns=CHART_COLUMNS)


def build_narrative_data() -> pd.DataFrame:
    rows = _flatten(values.NARRATIVE_PAGES, base=lambda p: {"page_number": p["page"]})
    frame = pd.DataFrame(rows)
    frame["category"] = frame.get("category", "Overall")
    frame["category"] = frame["category"].fillna("Overall")
    frame["year"] = frame.get("year", SURVEY_YEAR)
    frame["year"] = frame["year"].fillna(SURVEY_YEAR).astype(int)
    return frame[NARRATIVE_COLUMNS]


def build_geographical_data() -> pd.DataFrame:
    rows = _flatten(values.GEOGRAPHY_PAGES, base=lambda p: {"page_number": p["page"]})
    return pd.DataFrame(rows, columns=GEOGRAPHY_COLUMNS)


def build_bank_rankings() -> pd.DataFrame:
    rows = _flatten(values.RANKING_PAGES, base=lambda p: {"page_number": p["page"]})
    frame = pd.DataFrame(rows)
    frame["tier"] = frame.get("tier", "Not Applicable")
    frame["tier"] = frame["tier"].fillna("Not Applicable")
    return frame[RANKING_COLUMNS]


def _narrative_theme(metric: str) -> str:
    for needle, theme in NARRATIVE_THEME_RULES:
        if needle in metric:
            return theme
    return "other"


def build_indicators(chart: pd.DataFrame, narrative: pd.DataFrame, geography: pd.DataFrame) -> pd.DataFrame:
    """One tidy table of every numeric indicator, with its theme, page and source."""
    chart_part = pd.DataFrame({
        "source_type": "chart", "theme": chart["chart_name"].map(THEMES).fillna("other"),
        "indicator": chart["chart_name"], "category": chart["category"], "year": chart["year"],
        "value": chart["value"], "unit": chart["unit"], "page_number": chart["page_number"],
        "extraction_method": chart["extraction_method"], "source_text": "", "notes": chart["notes"]})
    narrative_part = pd.DataFrame({
        "source_type": "narrative", "theme": narrative["metric"].map(_narrative_theme),
        "indicator": narrative["metric"], "category": narrative["category"], "year": narrative["year"],
        "value": narrative["value"], "unit": narrative["unit"], "page_number": narrative["page_number"],
        "extraction_method": "copied_from_text", "source_text": narrative["source_text"],
        "notes": narrative["notes"]})
    geography_part = pd.DataFrame({
        "source_type": "narrative", "theme": "geography", "indicator": "Respondent share by county",
        "category": geography["county"], "year": SURVEY_YEAR, "value": geography["value"],
        "unit": geography["unit"], "page_number": geography["page_number"],
        "extraction_method": "copied_from_text", "source_text": geography["source_text"],
        "notes": geography["notes"]})
    table = pd.concat([chart_part, narrative_part, geography_part], ignore_index=True)
    table["value"] = pd.to_numeric(table["value"])
    table.insert(0, "record_id", [f"KBA-{n:03d}" for n in range(1, len(table) + 1)])
    return table[INDICATOR_COLUMNS]


def build_all() -> dict:
    """Every KBA table, keyed by output name (no file extension)."""
    chart, narrative = build_chart_data(), build_narrative_data()
    geography, rankings = build_geographical_data(), build_bank_rankings()
    return {
        "kba_chart_data": chart,
        "kba_narrative_data": narrative,
        "kba_geographical_data": geography,
        "kba_bank_rankings": rankings,
        "kba_indicators": build_indicators(chart, narrative, geography),
    }


def save_tables(tables: dict, output_dir: Path = PROCESSED_DIR) -> list:
    """Write each table as UTF-8 CSV. Only the given folder is written to."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, table in tables.items():
        path = output_dir / f"{name}.csv"
        table.to_csv(path, index=False, encoding="utf-8")
        paths.append(path)
    return paths

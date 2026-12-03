"""Data dictionary for the KBA tables written to data/processed/."""

from __future__ import annotations

import pandas as pd

_SHARED = {
    "page_number": ("integer", "Page of KBA Customer Satisfaction Survey Report 2024 the value comes from"),
    "unit": ("text", "Unit of the value, usually percent"),
    "source_text": ("text", "Sentence copied from the report (narrative rows only)"),
    "notes": ("text", "Extraction note, e.g. a conflict between report text and chart"),
    "year": ("integer", "Survey year the value refers to (2022, 2023 or 2024)"),
    "value": ("number", "Reported value as printed in the report, not recalculated"),
    "category": ("text", "Answer option, group or series the value belongs to"),
    "extraction_method": ("text", "manual_visual = chart value read from the rendered page; narrative_text = copied from report text"),
}

_TABLE_SPECIFIC = {
    "kba_chart_data": {
        "chart_name": ("text", "Title of the chart on the page"),
    },
    "kba_narrative_data": {
        "metric": ("text", "Indicator named in the report text"),
    },
    "kba_geographical_data": {
        "county": ("text", "County name as printed"),
    },
    "kba_bank_rankings": {
        "ranking_category": ("text", "What the banks are ranked on"),
        "tier": ("text", "Bank tier the ranking belongs to"),
        "rank": ("integer", "Position within the tier (1 = top)"),
        "bank_name": ("text", "Bank as named in the report"),
    },
    "kba_indicators": {
        "record_id": ("text", "Stable id, KBA-001 onwards"),
        "source_type": ("text", "chart, narrative or geography: which extracted table the row came from"),
        "theme": ("text", "Analysis theme assigned by rule in src/kba/extract.py"),
        "indicator": ("text", "Chart name or metric the value belongs to"),
    },
}


def build_dictionary(tables: dict) -> pd.DataFrame:
    """One row per column of every table, with type, description and observed completeness."""
    rows = []
    for name, table in tables.items():
        specific = _TABLE_SPECIFIC.get(name, {})
        for column in table.columns:
            kind, meaning = specific.get(column) or _SHARED.get(column, ("text", ""))
            rows.append({
                "table": name,
                "column": column,
                "data_type": kind,
                "description": meaning,
                "non_missing_rows": int(table[column].notna().sum()),
                "total_rows": len(table),
            })
    return pd.DataFrame(rows)

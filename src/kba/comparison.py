"""Side-by-side reading of KBA survey indicators and Google Play review patterns.

The two sources are different populations measured in different ways, so this module only sets
indicators next to each other. It never converts one into the other or calls them equivalent.
"""

from __future__ import annotations

import pandas as pd

from src.analysis import eda_prep, eda_tables

# Analyst mapping from a KBA switching factor to the closest review category. "fit" says how
# close the match is; it is a judgement, not something either dataset states.
SWITCHING_TO_REVIEW_CATEGORY = [
    ("Poor Customer Service", ["CUSTOMER_SUPPORT"], "close"),
    ("Poor Issue Resolution", ["CUSTOMER_SUPPORT"], "partial"),
    ("Inconvenient Mobile Services", ["APP_PERFORMANCE", "LOGIN_AUTHENTICATION"], "partial"),
    ("Security Concerns", ["LOGIN_AUTHENTICATION"], "weak"),
    ("Limited Access", ["SERVICE_LIMITATIONS"], "partial"),
    ("High Fees", [], "not modelled (FEES_CHARGES was dropped: too few labelled reviews)"),
    ("Lack of Transparency", [], "no matching review category"),
    ("Long Waiting Times", [], "no matching review category"),
    ("PWD Accessibility Issues", [], "no matching review category"),
    ("Better Products from Other Banks", [], "no matching review category"),
    ("Others", [], "no matching review category"),
]

POPULATIONS = pd.DataFrame([
    ("Who", "Bank customers who answered a survey",
     "People who chose to review a banking app on Google Play"),
    ("Unit measured", "Banking overall (branches, agents, ATMs, app, support)",
     "One mobile app: Equity Mobile, KCB Mobile or MCo-opCash"),
    ("How collected", "Online survey on SurveyMonkey, shared by KBA member banks (report p. 11, 33)",
     "Public reviews scraped from Google Play"),
    ("Size", "37,471 responses in 2024 (report p. 11)", "16,693 reviews; 1,200 hand-labelled"),
    ("Time", "Survey year 2024; fieldwork dates not stated in the extracted pages",
     "1 November 2024 to 12 November 2026"),
    ("Banks covered", "Banks not named in the report; only top-three rankings are given",
     "Three banks only"),
    ("Scale", "Five-level rating (Very Poor to Excellent), multi-answer questions, NPS",
     "1 to 5 star rating plus free text labelled into 7 categories"),
], columns=["aspect", "KBA survey", "Google Play reviews"])


def review_files_available() -> bool:
    """Are the processed reviews and the reconciled annotations on disk?"""
    return eda_prep.PROCESSED_CSV.exists() and eda_prep.ANNOTATION_RECONCILED_XLSX.exists()


def load_review_side() -> dict:
    """The review data the comparison uses, read from the project's own files."""
    reviews = eda_prep.prepare_review_data(eda_prep.load_processed_reviews())
    annotations = eda_prep.prepare_annotated_reviews(
        eda_prep.load_processed_reviews(), eda_prep.load_reconciled_annotations())
    return {"reviews": reviews, "annotations": annotations}


def review_ratings_by_app(reviews: pd.DataFrame) -> pd.DataFrame:
    """Review counts, mean rating and star-rating shares for each app."""
    shares = eda_tables.compute_satisfaction_by_app(reviews)
    summary = reviews.groupby("app_name")["score"].agg(reviews="count", mean_rating="mean")
    table = summary.join(shares).round(2)
    return table.rename(columns={"Negative": "1-2 stars (%)", "Neutral": "3 stars (%)",
                                 "Positive": "4-5 stars (%)"})


def switching_vs_reviews(drivers: pd.DataFrame, complaint_summary: pd.DataFrame) -> pd.DataFrame:
    """KBA switching factors next to the share of reported problems in the closest review categories."""
    share = complaint_summary["% of All Complaints"]
    rows = []
    for factor, categories, fit in SWITCHING_TO_REVIEW_CATEGORY:
        match = drivers[drivers["chart_factor"] == factor].iloc[0]
        reviews_share = round(float(share.reindex(categories).fillna(0).sum()), 2) if categories else None
        rows.append({
            "KBA switching factor": factor,
            "KBA lowest reported (%)": match["lowest_reported"],
            "KBA highest reported (%)": match["highest_reported"],
            "closest review category": ", ".join(categories) if categories else "-",
            "share of reported problems in reviews (%)": reviews_share,
            "fit": fit,
        })
    return pd.DataFrame(rows)


def satisfaction_vs_reviews(bands: pd.DataFrame, ratings_by_app: pd.DataFrame) -> pd.DataFrame:
    """KBA satisfaction bands (2024) and star-rating shares for each app, as one reading table."""
    rows = [{"source": "KBA survey 2024 (all respondents)", "measure": "Good or better",
             "value": bands.loc["Good or better", "2024"]},
            {"source": "KBA survey 2024 (all respondents)", "measure": "Average or worse",
             "value": bands.loc["Average or worse", "2024"]}]
    for app, row in ratings_by_app.iterrows():
        rows.append({"source": f"{app} reviews", "measure": "4-5 stars", "value": row["4-5 stars (%)"]})
        rows.append({"source": f"{app} reviews", "measure": "1-2 stars", "value": row["1-2 stars (%)"]})
    return pd.DataFrame(rows)

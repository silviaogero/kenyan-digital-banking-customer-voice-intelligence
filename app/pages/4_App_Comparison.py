"""
Sauti Insights - App Comparison Dashboard

Purpose
-------
Compare customer feedback, ratings and experiences across Kenyan
digital banking applications.

Dashboard sections
------------------
1. Application Overview
2. Customer Rating Comparison
3. Customer Sentiment Comparison
4. Customer Issue Comparison
5. Application Performance Trends
6. Key Comparison Insights
"""

# ============================================================
# 1. IMPORTS AND PROJECT CONFIGURATION
# ============================================================

from pathlib import Path
import sys

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.utils.ui import apply_app_style, render_sidebar
from src.deployment.data import load_deployment_data
from src.deployment.schema import CATEGORIES


# ============================================================
# 2. CONSTANTS
# ============================================================

PAGE_TITLE = "App Comparison | Sauti Insights"
VALID_SENTIMENTS = ["positive", "neutral", "negative"]
RATING_COLUMNS = ["1 Star", "2 Stars", "3 Stars", "4 Stars", "5 Stars"]
RATING_GROUPS = ["Positive", "Neutral", "Negative"]

OPTIONAL_COLUMNS = [
    "review_id",
    "review_text",
    "rating",
    "review_date",
    "category",
    "category_source",
    "sentiment_rating",
    "sentiment_text",
    "sentiment_score",
]


# ============================================================
# 3. PAGE CONFIGURATION AND SHARED UI
# ============================================================

st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon="📊",
    layout="wide",
)

apply_app_style()
render_sidebar()


# ============================================================
# 4. DATA LOADING AND PREPARATION
# ============================================================

@st.cache_data(show_spinner="Loading application data...")
def get_historical_data():
    """Load the project's historical deployment dataset."""
    return load_deployment_data()


def get_active_dataset():
    """
    Return the active dataset.

    Historical deployment data is used by default. The session-state
    key is retained as the integration point for the future shared
    dataset manager and user-uploaded datasets.
    """
    active_data = st.session_state.get("active_dataset")

    if isinstance(active_data, pd.DataFrame):
        return active_data.copy()

    return get_historical_data().copy()


def prepare_comparison_data(data):
    """
    Validate and standardize the columns used by this dashboard.

    Only app_name is essential for application-level comparison.
    Other analytical fields are optional so datasets that do not yet
    contain sentiment or category outputs can still use the sections
    supported by their available fields.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("The active dataset must be a pandas DataFrame.")

    if "app_name" not in data.columns:
        raise ValueError(
            "The dataset must contain an 'app_name' column "
            "to compare banking applications."
        )

    data = data.copy()

    for column in OPTIONAL_COLUMNS:
        if column not in data.columns:
            data[column] = pd.NA

    data["app_name"] = (
        data["app_name"]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
        .fillna("Unknown")
    )

    data["rating"] = pd.to_numeric(data["rating"], errors="coerce")
    data["sentiment_score"] = pd.to_numeric(
        data["sentiment_score"],
        errors="coerce",
    )
    data["review_date"] = pd.to_datetime(
        data["review_date"],
        errors="coerce",
    )

    for column in [
        "category",
        "category_source",
        "sentiment_rating",
        "sentiment_text",
    ]:
        data[column] = data[column].astype("string").str.strip()

    data["sentiment_text"] = data["sentiment_text"].str.lower()

    return data


def load_comparison_data():
    """Load and prepare the active dataset with user-friendly errors."""
    try:
        return prepare_comparison_data(get_active_dataset())
    except Exception as exc:
        st.error("Unable to load application comparison data.")
        st.exception(exc)
        st.stop()


# ============================================================
# 5. REUSABLE ANALYTICS AND DISPLAY HELPERS
# ============================================================

def percentage_by_row(counts):
    """Convert row-wise counts into within-application percentages."""
    denominators = counts.sum(axis=1).replace(0, pd.NA)
    return counts.div(denominators, axis=0).mul(100).fillna(0)


def sentiment_data(data):
    """Return rows with valid positive, neutral or negative text sentiment."""
    result = data.dropna(subset=["sentiment_text"]).copy()
    result["sentiment_text"] = result["sentiment_text"].astype("string").str.strip().str.lower()
    return result[result["sentiment_text"].isin(VALID_SENTIMENTS)].copy()


def valid_rating_data(data):
    """Return rows with valid star ratings from 1 to 5."""
    result = data.dropna(subset=["rating"]).copy()
    return result[result["rating"].between(1, 5)].copy()


def category_data(data):
    """Return rows assigned to one of the project's approved categories."""
    return data[data["category"].isin(CATEGORIES)].copy()


def format_dataframe(data, formats=None):
    """Display a consistently formatted, full-width dataframe."""
    st.dataframe(
        data.style.format(formats or {}, na_rep="N/A"),
        use_container_width=True,
        hide_index=True,
    )


def add_insight(results, area, finding, observation):
    """Append a consistently structured comparison insight."""
    results.append(
        {
            "Area": area,
            "Finding": finding,
            "Observation": observation,
        }
    )


# ============================================================
# 6. PAGE HEADER
# ============================================================

def render_page_header():
    st.title("📊 Application Comparison")
    st.write(
        """
        Compare customer experiences across different banking
        applications using customer ratings, sentiment and reported
        issues. The dashboard highlights differences in customer
        feedback and areas that may require further attention.
        """
    )
    st.divider()


# ============================================================
# 7. SHARED COMPARISON FILTERS
# ============================================================

def apply_comparison_filters(data):
    """Render shared application/date filters and return filtered data."""
    st.header("Comparison Filters")
    st.write(
        "Select the applications and review period you want to compare. "
        "All dashboard sections use these filters."
    )

    filter_col1, filter_col2 = st.columns(2)

    available_apps = sorted(data["app_name"].dropna().unique().tolist())

    with filter_col1:
        selected_apps = st.multiselect(
            "Select Banking Applications",
            options=available_apps,
            default=available_apps,
        )

    valid_dates = data["review_date"].dropna()

    with filter_col2:
        if not valid_dates.empty:
            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()
            selected_dates = st.date_input(
                "Review Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
            )
        else:
            selected_dates = None

    filtered = data[data["app_name"].isin(selected_apps)].copy()

    if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
        filtered = filtered[
            filtered["review_date"].dt.date.between(start_date, end_date)
        ]
    elif selected_dates is None:
        # If no records have dates, retain the selected applications.
        pass

    st.caption(f"{len(filtered):,} reviews included in the comparison.")
    st.divider()

    return filtered


# ============================================================
# 8. APPLICATION OVERVIEW
# ============================================================

def render_application_overview(data):
    st.header("1. Application Overview")
    st.write(
        """
        Review the number of records available for each application,
        average customer ratings and the coverage of category
        classification.
        """
    )

    if data.empty:
        st.warning("No reviews are available for the selected filters.")
        return

    summary = (
        data.groupby("app_name", dropna=False)
        .agg(
            Total_Reviews=("app_name", "size"),
            Average_Rating=("rating", "mean"),
            Rated_Reviews=("rating", "count"),
            Classified_Reviews=("category", lambda values: values.isin(CATEGORIES).sum()),
        )
        .reset_index()
        .rename(
            columns={
                "app_name": "Application",
                "Total_Reviews": "Total Reviews",
                "Average_Rating": "Average Rating",
                "Rated_Reviews": "Rated Reviews",
                "Classified_Reviews": "Classified Reviews",
            }
        )
    )

    total_reviews = len(data)
    overall_rating = data["rating"].mean()
    total_classified = data["category"].isin(CATEGORIES).sum()

    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Applications Compared", f"{data['app_name'].nunique():,}")
    metric2.metric("Total Reviews", f"{total_reviews:,}")
    metric3.metric(
        "Overall Average Rating",
        f"{overall_rating:.2f} / 5" if pd.notna(overall_rating) else "Unavailable",
    )
    metric4.metric("Classified Reviews", f"{total_classified:,}")

    summary["Review Share (%)"] = summary["Total Reviews"] / total_reviews * 100

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Review Volume by Application")
        st.bar_chart(summary.set_index("Application")[["Total Reviews"]])

    with chart_col2:
        st.subheader("Share of Total Reviews")
        st.bar_chart(summary.set_index("Application")[["Review Share (%)"]])

    st.subheader("Application Performance Summary")
    format_dataframe(
        summary,
        {
            "Total Reviews": "{:,.0f}",
            "Average Rating": "{:.2f}",
            "Rated Reviews": "{:,.0f}",
            "Classified Reviews": "{:,.0f}",
            "Review Share (%)": "{:.2f}%",
        },
    )

    st.caption(
        "Review share represents each application's proportion of this dataset, "
        "not its market share or total user population."
    )


# ============================================================
# 9. CUSTOMER RATING COMPARISON
# ============================================================

def render_rating_comparison(data):
    st.divider()
    st.header("2. Customer Rating Comparison")
    st.write(
        "Compare average star ratings, rating distributions and the "
        "proportions of positive, neutral and negative ratings."
    )

    ratings = valid_rating_data(data)

    if ratings.empty:
        st.info("No valid customer ratings are available for the selected filters.")
        return

    average_ratings = (
        ratings.groupby("app_name")["rating"]
        .mean()
        .sort_values(ascending=False)
    )

    rating_counts = pd.crosstab(ratings["app_name"], ratings["rating"])
    rating_counts = rating_counts.reindex(columns=[1, 2, 3, 4, 5], fill_value=0)
    rating_counts.columns = RATING_COLUMNS

    rating_percentages = percentage_by_row(rating_counts)

    def classify_rating(value):
        if value >= 4:
            return "Positive"
        if value == 3:
            return "Neutral"
        return "Negative"

    ratings["Rating Sentiment"] = ratings["rating"].apply(classify_rating)
    group_counts = pd.crosstab(ratings["app_name"], ratings["Rating Sentiment"])
    group_counts = group_counts.reindex(columns=RATING_GROUPS, fill_value=0)
    group_percentages = percentage_by_row(group_counts)

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Average Customer Rating")
        st.bar_chart(average_ratings.rename("Average Rating"))

    with chart_col2:
        st.subheader("Rating Distribution")
        st.bar_chart(rating_counts)

    st.subheader("Rating Distribution Within Each Application (%)")
    st.bar_chart(rating_percentages)

    st.subheader("Positive, Neutral and Negative Ratings")
    st.caption("Positive: 4–5 stars | Neutral: 3 stars | Negative: 1–2 stars")
    st.bar_chart(group_percentages)

    summary = (
        ratings.groupby("app_name")["rating"]
        .agg(Rated_Reviews="count", Average_Rating="mean", Median_Rating="median")
        .join(group_percentages)
        .reset_index()
        .rename(
            columns={
                "app_name": "Application",
                "Rated_Reviews": "Rated Reviews",
                "Average_Rating": "Average Rating",
                "Median_Rating": "Median Rating",
            }
        )
        .sort_values("Average Rating", ascending=False)
    )

    summary = summary.rename(
        columns={
            "Positive": "Positive (%)",
            "Neutral": "Neutral (%)",
            "Negative": "Negative (%)",
        }
    )

    st.subheader("Application Rating Summary")
    format_dataframe(
        summary,
        {
            "Rated Reviews": "{:,.0f}",
            "Average Rating": "{:.2f}",
            "Median Rating": "{:.2f}",
            "Positive (%)": "{:.2f}%",
            "Neutral (%)": "{:.2f}%",
            "Negative (%)": "{:.2f}%",
        },
    )

    st.subheader("Key Rating Findings")
    highest = summary.iloc[0]
    lowest = summary.iloc[-1]
    finding_col1, finding_col2 = st.columns(2)

    finding_col1.metric(
        "Highest Average Rating",
        highest["Application"],
        f"{highest['Average Rating']:.2f} / 5",
    )
    finding_col2.metric(
        "Lowest Average Rating",
        lowest["Application"],
        f"{lowest['Average Rating']:.2f} / 5",
    )

    st.caption(
        "Rating sentiment is derived from star ratings and is separate "
        "from text-based sentiment analysis. Only ratings from 1 to 5 "
        "are included."
    )


# ============================================================
# 10. CUSTOMER SENTIMENT COMPARISON
# ============================================================

def render_sentiment_comparison(data):
    st.divider()
    st.header("3. Customer Sentiment Comparison")
    st.write(
        "Compare positive, neutral and negative text sentiment across "
        "applications using the existing sentiment labels and scores."
    )

    sentiments = sentiment_data(data)

    if sentiments.empty:
        st.info("No valid text-based sentiment results are available for the selected filters.")
        return

    counts = pd.crosstab(sentiments["app_name"], sentiments["sentiment_text"])
    counts = counts.reindex(columns=VALID_SENTIMENTS, fill_value=0)
    counts.columns = ["Positive", "Neutral", "Negative"]
    percentages = percentage_by_row(counts)

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Customer Sentiment Distribution")
        st.bar_chart(counts)

    with chart_col2:
        st.subheader("Sentiment Distribution Within Each Application (%)")
        st.bar_chart(percentages)

    score_data = sentiments.dropna(subset=["sentiment_score"])
    st.subheader("Average Text Sentiment Score")

    if score_data.empty:
        st.info("No valid sentiment scores are available for comparison.")
        average_scores = pd.Series(dtype="float64", name="Average Sentiment Score")
    else:
        average_scores = (
            score_data.groupby("app_name")["sentiment_score"]
            .mean()
            .sort_values(ascending=False)
        )
        st.bar_chart(average_scores.rename("Average Sentiment Score"))

    summary = counts.copy()
    summary["Total Reviews"] = counts.sum(axis=1)
    summary["Positive (%)"] = percentages["Positive"]
    summary["Neutral (%)"] = percentages["Neutral"]
    summary["Negative (%)"] = percentages["Negative"]
    summary["Average Sentiment Score"] = average_scores
    summary = summary.reset_index().rename(columns={"app_name": "Application"})

    st.subheader("Application Sentiment Summary")
    format_dataframe(
        summary,
        {
            "Positive": "{:,.0f}",
            "Neutral": "{:,.0f}",
            "Negative": "{:,.0f}",
            "Total Reviews": "{:,.0f}",
            "Positive (%)": "{:.2f}%",
            "Neutral (%)": "{:.2f}%",
            "Negative (%)": "{:.2f}%",
            "Average Sentiment Score": "{:.3f}",
        },
    )

    st.subheader("Key Sentiment Findings")
    finding_col1, finding_col2 = st.columns(2)
    finding_col1.metric(
        "Highest Positive Sentiment",
        percentages["Positive"].idxmax(),
        f"{percentages['Positive'].max():.2f}%",
    )
    finding_col2.metric(
        "Highest Negative Sentiment",
        percentages["Negative"].idxmax(),
        f"{percentages['Negative'].max():.2f}%",
    )

    st.caption(
        "Text sentiment uses the existing VADER results and is distinct from "
        "rating-based sentiment. These descriptive results do not establish causation."
    )


# ============================================================
# 11. CUSTOMER ISSUE COMPARISON
# ============================================================

def render_issue_comparison(data):
    st.divider()
    st.header("4. Customer Issue Comparison")
    st.write(
        "Compare the frequency and relative distribution of approved "
        "customer feedback categories across banking applications."
    )

    categories = category_data(data)

    if categories.empty:
        st.info("No valid category assignments are available for the selected filters.")
        return

    counts = pd.crosstab(categories["app_name"], categories["category"])
    counts = counts.reindex(columns=CATEGORIES, fill_value=0)
    percentages = percentage_by_row(counts)

    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Customer Issue Distribution")
        st.bar_chart(counts)

    with chart_col2:
        st.subheader("Category Distribution Within Each Application (%)")
        st.bar_chart(percentages)

    count_summary = (
        counts.reset_index()
        .melt(id_vars="app_name", var_name="Category", value_name="Review Count")
        .rename(columns={"app_name": "Application"})
    )
    percentage_summary = (
        percentages.reset_index()
        .melt(id_vars="app_name", var_name="Category", value_name="Percentage (%)")
        .rename(columns={"app_name": "Application"})
    )
    comparison_summary = count_summary.merge(
        percentage_summary,
        on=["Application", "Category"],
        how="left",
    )

    st.subheader("Application Category Comparison")
    format_dataframe(
        comparison_summary,
        {"Review Count": "{:,.0f}", "Percentage (%)": "{:.2f}%"},
    )

    leading_rows = []
    for app_name in counts.index:
        app_counts = counts.loc[app_name]
        if app_counts.sum() == 0:
            continue
        leading_category = app_counts.idxmax()
        leading_rows.append(
            {
                "Application": app_name,
                "Most Reported Category": leading_category,
                "Review Count": app_counts.max(),
                "Percentage (%)": percentages.loc[app_name, leading_category],
            }
        )

    st.subheader("Most Reported Customer Issue per Application")
    format_dataframe(
        pd.DataFrame(leading_rows),
        {"Review Count": "{:,.0f}", "Percentage (%)": "{:.2f}%"},
    )

    category_presence = counts.gt(0).sum(axis=0)
    common_issues = pd.DataFrame(
        {
            "Category": category_presence.index,
            "Applications Reporting Category": category_presence.values,
            "Total Reviews": counts.sum(axis=0).values,
        }
    ).sort_values(
        ["Applications Reporting Category", "Total Reviews"],
        ascending=False,
    )

    st.subheader("Common Customer Issues Across Applications")
    format_dataframe(
        common_issues,
        {
            "Applications Reporting Category": "{:,.0f}",
            "Total Reviews": "{:,.0f}",
        },
    )

    st.subheader("Key Issue Findings")
    finding_col1, finding_col2 = st.columns(2)
    finding_col1.metric(
        "Most Reported Category Overall",
        counts.sum(axis=0).idxmax(),
        f"{counts.sum(axis=0).max():,} reviews",
    )
    finding_col2.metric(
        "Most Widespread Category",
        category_presence.idxmax(),
        f"{category_presence.max()} applications",
    )

    st.caption(
        "Category percentages use each application's classified reviews as "
        "the denominator. A category appearing in several applications does "
        "not necessarily indicate the same cause or severity."
    )


# ============================================================
# 12. APPLICATION PERFORMANCE TRENDS
# ============================================================

def render_performance_trends(data):
    st.divider()
    st.header("5. Application Performance Trends")
    st.write(
        "Examine monthly changes in review activity, average customer "
        "ratings and positive text sentiment across applications."
    )

    trends = data.dropna(subset=["review_date"]).copy()

    if trends.empty:
        st.info("No valid review dates are available for the selected filters.")
        return

    trends["Review Month"] = (
        trends["review_date"].dt.to_period("M").dt.to_timestamp()
    )

    st.subheader("Monthly Review Volume")
    monthly_volume = (
        trends.groupby(["Review Month", "app_name"])
        .size()
        .unstack(fill_value=0)
        .sort_index()
    )
    st.line_chart(monthly_volume)

    st.subheader("Monthly Average Customer Rating")
    rating_trends = valid_rating_data(trends)

    if rating_trends.empty:
        monthly_ratings = pd.Series(dtype="float64", name="Average Rating")
        st.info("No valid customer ratings are available for monthly comparison.")
    else:
        monthly_ratings = (
            rating_trends.groupby(["Review Month", "app_name"])["rating"]
            .mean()
            .unstack()
            .sort_index()
        )
        st.line_chart(monthly_ratings)

    st.subheader("Monthly Positive Sentiment")
    sentiment_trends = sentiment_data(trends)

    if sentiment_trends.empty:
        monthly_positive = pd.Series(
            dtype="float64",
            name="Positive Sentiment (%)",
        )
        st.info("No valid text sentiment results are available for monthly comparison.")
    else:
        sentiment_trends = sentiment_trends.copy()
        sentiment_trends["Is Positive"] = (
            sentiment_trends["sentiment_text"] == "positive"
        ).astype(int)

        monthly_positive = (
            sentiment_trends.groupby(["Review Month", "app_name"])["Is Positive"]
            .mean()
            .mul(100)
            .unstack()
            .sort_index()
        )
        st.line_chart(monthly_positive)

    # Combine monthly metrics into one summary table.
    volume_summary = (
        trends.groupby(["Review Month", "app_name"])
        .size()
        .rename("Review Count")
    )

    if rating_trends.empty:
        rating_summary = pd.Series(dtype="float64", name="Average Rating")
    else:
        rating_summary = (
            rating_trends.groupby(["Review Month", "app_name"])["rating"]
            .mean()
            .rename("Average Rating")
        )

    if sentiment_trends.empty:
        sentiment_summary = pd.Series(
            dtype="float64",
            name="Positive Sentiment (%)",
        )
    else:
        sentiment_summary = (
            sentiment_trends.groupby(["Review Month", "app_name"])["Is Positive"]
            .mean()
            .mul(100)
            .rename("Positive Sentiment (%)")
        )

    monthly_summary = pd.concat(
        [volume_summary, rating_summary, sentiment_summary],
        axis=1,
    ).reset_index().rename(
        columns={
            "Review Month": "Month",
            "app_name": "Application",
        }
    )

    st.subheader("Monthly Performance Summary")
    format_dataframe(
        monthly_summary,
        {
            "Review Count": "{:,.0f}",
            "Average Rating": "{:.2f}",
            "Positive Sentiment (%)": "{:.2f}%",
        },
    )

    st.metric("Months Covered", f"{trends['Review Month'].nunique():,}")
    st.caption(
        "Monthly metrics use records with valid dates and the relevant "
        "measurements. Missing ratings or sentiment values are excluded "
        "from their respective calculations. Trends do not establish causation."
    )


# ============================================================
# 13. KEY COMPARISON INSIGHTS
# ============================================================

def render_comparison_insights(data):
    st.divider()
    st.header("6. Key Comparison Insights")
    st.write(
        "Review the main differences in customer feedback across the "
        "selected applications and review period."
    )

    if data.empty:
        st.info("No data is available to generate comparison insights.")
        return

    results = []

    # Review volume
    review_volumes = data["app_name"].value_counts()
    if not review_volumes.empty:
        add_insight(
            results,
            "Review Volume",
            review_volumes.idxmax(),
            f"{review_volumes.max():,} reviews in the selected dataset.",
        )

    # Average rating
    ratings = valid_rating_data(data)
    if not ratings.empty:
        average_ratings = ratings.groupby("app_name")["rating"].mean()
        add_insight(
            results,
            "Highest Average Rating",
            average_ratings.idxmax(),
            f"Average rating of {average_ratings.max():.2f} / 5.",
        )
        add_insight(
            results,
            "Lowest Average Rating",
            average_ratings.idxmin(),
            f"Average rating of {average_ratings.min():.2f} / 5.",
        )

    # Text sentiment
    sentiments = sentiment_data(data)
    if not sentiments.empty:
        distribution = pd.crosstab(
            sentiments["app_name"],
            sentiments["sentiment_text"],
            normalize="index",
        ).mul(100)

        distribution = distribution.reindex(
            columns=VALID_SENTIMENTS,
            fill_value=0,
        )

        positive_app = distribution["positive"].idxmax()
        negative_app = distribution["negative"].idxmax()

        add_insight(
            results,
            "Highest Positive Sentiment",
            positive_app,
            f"{distribution.loc[positive_app, 'positive']:.2f}% "
            "of valid text sentiment results.",
        )
        add_insight(
            results,
            "Highest Negative Sentiment",
            negative_app,
            f"{distribution.loc[negative_app, 'negative']:.2f}% "
            "of valid text sentiment results.",
        )

    # Category insights
    categories = category_data(data)
    if not categories.empty:
        category_counts = categories["category"].value_counts()
        add_insight(
            results,
            "Most Reported Category",
            category_counts.idxmax(),
            f"{category_counts.max():,} classified reviews.",
        )

        app_category_counts = pd.crosstab(
            categories["app_name"],
            categories["category"],
        )

        leading_rows = []
        for app_name in app_category_counts.index:
            app_counts = app_category_counts.loc[app_name]
            if app_counts.sum() == 0:
                continue

            leading_category = app_counts.idxmax()
            leading_rows.append(
                {
                    "Application": app_name,
                    "Leading Category": leading_category,
                    "Review Count": app_counts.max(),
                    "Percentage (%)": app_counts.max() / app_counts.sum() * 100,
                }
            )

        st.subheader("Leading Customer Issue per Application")
        format_dataframe(
            pd.DataFrame(leading_rows),
            {"Review Count": "{:,.0f}", "Percentage (%)": "{:.2f}%"},
        )

    st.subheader("Overall Comparison Findings")
    if results:
        format_dataframe(pd.DataFrame(results))
    else:
        st.info("There is insufficient valid information to generate comparative findings.")

    st.subheader("Interpreting the Results")
    st.write(
        """
        These findings provide a descriptive comparison of customer
        feedback across the selected banking applications.

        Higher review volumes indicate greater representation in the
        collected dataset, not necessarily a larger customer base.

        Average ratings and sentiment percentages should be interpreted
        alongside the number of reviews available for each application.

        The findings describe observed customer feedback and should not
        be interpreted as proof of the underlying causes of satisfaction
        or dissatisfaction.
        """
    )

    st.caption(
        "Findings are recalculated using the active dataset and selected "
        "filters. Missing measurements are excluded from their respective comparisons."
    )


# ============================================================
# 14. FOOTER
# ============================================================

def render_footer():
    st.divider()
    st.caption(
        "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
    )


# ============================================================
# 15. DASHBOARD EXECUTION
# ============================================================

def main():
    """Run the dashboard in its intended top-to-bottom order."""
    reviews = load_comparison_data()

    render_page_header()
    filtered_reviews = apply_comparison_filters(reviews)

    render_application_overview(filtered_reviews)
    render_rating_comparison(filtered_reviews)
    render_sentiment_comparison(filtered_reviews)
    render_issue_comparison(filtered_reviews)
    render_performance_trends(filtered_reviews)
    render_comparison_insights(filtered_reviews)

    render_footer()


if __name__ == "__main__":
    main()

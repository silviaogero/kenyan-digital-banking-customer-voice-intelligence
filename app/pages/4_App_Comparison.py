from pathlib import Path
import sys

import pandas as pd
import streamlit as st


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.utils.ui import (
    apply_app_style,
    render_sidebar,
    render_metric_card,
)

from src.deployment.dataset_manager import (
    get_active_dataset,
    render_dataset_selector,
)

from src.deployment.schema import CATEGORIES


PAGE_TITLE = "Sauti Insights | App Comparison"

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
# 2. PAGE CONFIGURATION AND SHARED UI
# ============================================================

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"


st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


apply_app_style()
render_sidebar()
render_dataset_selector()


# ============================================================
# 5. PAGE STYLING
# ============================================================

st.markdown(
    """
    <style>
    .page-header {
        background: linear-gradient(
            115deg,
            #0B2F59 0%,
            #104B70 65%,
            #087F91 100%
        );
        padding: 24px 28px;
        border-radius: 16px;
        margin-bottom: 22px;
    }
    .page-eyebrow {
        color: #5DE0C0;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1.3px;
        margin-bottom: 8px;
    }
    .page-title {
        color: #FFFFFF;
        font-size: 28px;
        font-weight: 750;
        margin: 0 0 8px 0;
    }
    .page-description {
        color: #DCEAF5;
        font-size: 14px;
        line-height: 1.6;
        margin: 0;
        max-width: 800px;
    }
    .section-heading {
        color: #0B2F59;
        font-size: 19px;
        font-weight: 700;
        margin-bottom: 4px;
    }
    .section-description {
        color: #718096;
        font-size: 13px;
        line-height: 1.6;
        margin-bottom: 16px;
    }
    .insight-card {
        background: #F3F7FB;
        border: 1px solid #E5EAF0;
        border-radius: 12px;
        padding: 16px;
        height: 100%;
    }
    .insight-title {
        color: #0B2F59;
        font-size: 14px;
        font-weight: 700;
        margin-bottom: 7px;
    }
    .insight-description {
        color: #64748B;
        font-size: 12px;
        line-height: 1.6;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 1px solid #E5EAF0;
    }
    .stTabs [data-baseweb="tab"] {
        height: 45px;
        padding: 0 16px;
        font-weight: 600;
        color: #64748B;
    }
    .stTabs [aria-selected="true"] {
        color: #087D68 !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #08B99C;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Re-apply shared theme styles after page-specific CSS so active theme wins.
apply_app_style()  # Re-apply theme after local page styles



# ============================================================
# 3. DATA LOADING AND PREPARATION
# ============================================================
def prepare_comparison_data(data):
    """Validate and standardize the fields used by this dashboard."""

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

    data["rating"] = pd.to_numeric(
        data["rating"],
        errors="coerce",
    )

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
        data[column] = (
            data[column]
            .astype("string")
            .str.strip()
        )

    data["sentiment_text"] = data["sentiment_text"].str.lower()

    return data


def load_comparison_data():
    """Load and prepare the currently selected dataset."""

    try:
        data = prepare_comparison_data(get_active_dataset())

        return data

    except Exception as exc:
        st.error(
            "Unable to load the selected application comparison dataset."
        )

        with st.expander("Technical error details"):
            st.exception(exc)

        st.stop()


# ============================================================
# 4. REUSABLE ANALYTICS HELPERS
# ============================================================

def percentage_by_row(counts):
    """Calculate percentages within each application."""

    denominators = counts.sum(axis=1).replace(0, pd.NA)

    return (
        counts.div(denominators, axis=0)
        .mul(100)
        .fillna(0)
    )


def valid_rating_data(data):
    """Return records with valid ratings from 1 to 5."""

    ratings = data.dropna(subset=["rating"]).copy()

    return ratings[ratings["rating"].between(1, 5)].copy()


def sentiment_data(data):
    """Return records with valid text sentiment labels."""

    sentiments = data.dropna(subset=["sentiment_text"]).copy()

    sentiments["sentiment_text"] = (
        sentiments["sentiment_text"]
        .astype("string")
        .str.strip()
        .str.lower()
    )

    return sentiments[
        sentiments["sentiment_text"].isin(VALID_SENTIMENTS)
    ].copy()


def category_data(data):
    """Return records assigned to approved project categories."""

    return data[
        data["category"].isin(CATEGORIES)
    ].copy()


def format_dataframe(data, formats=None):
    """Display consistently formatted tables."""

    if data is None or data.empty:
        st.info("No records are available for this comparison.")
        return

    st.dataframe(
        data.style.format(
            formats or {},
            na_rep="N/A",
        ),
        use_container_width=True,
        hide_index=True,
    )


def add_insight(results, area, finding, observation):
    """Append a structured comparison finding."""

    results.append(
        {
            "Area": area,
            "Finding": finding,
            "Observation": observation,
        }
    )


# ============================================================
# 6. PAGE HEADER AND FILTER-RESPONSIVE METRICS
# ============================================================

def render_page_header():
    """Render the standard Sauti Insights dashboard header."""

    st.html(
        """
        <div class="page-header">
            <div class="page-eyebrow">
                CUSTOMER EXPERIENCE ANALYTICS
            </div>
            <h1 class="page-title">
                Application Comparison
            </h1>
            <p class="page-description">
                Compare customer ratings, text sentiment and reported
                issues across Kenya's digital banking applications.
            </p>
        </div>
        """
    )


def render_comparison_metrics(data):
    """Render KPI cards based on the currently filtered dataset."""

    if data.empty:
        st.warning("The active dataset contains no records.")
        return

    app_count = data["app_name"].nunique()
    review_count = len(data)
    rated_count = len(valid_rating_data(data))
    classified_count = len(category_data(data))

    col1, col2, col3, col4 = st.columns(4)

    render_metric_card(
        col1,
        "Applications Compared",
        f"{app_count:,}",
        "Number of banking applications in the current selection.",
    )

    render_metric_card(
        col2,
        "Total Reviews",
        f"{review_count:,}",
        "Reviews available after applying the selected filters.",
    )

    render_metric_card(
        col3,
        "Rated Reviews",
        f"{rated_count:,}",
        "Records with valid star ratings from 1 to 5.",
    )

    render_metric_card(
        col4,
        "Classified Reviews",
        f"{classified_count:,}",
        "Records assigned to approved project categories.",
    )


# ============================================================
# 7. SHARED FILTERS
# ============================================================

def apply_comparison_filters(data):

    with st.container(border=True):
        st.markdown("**Comparison filters**")
        st.caption(
            "These filters apply to every dashboard section."
        )

        filter_col1, filter_col2 = st.columns([1, 1])

        available_apps = sorted(
            data["app_name"].dropna().unique().tolist()
        )

        with filter_col1:
            selected_apps = st.multiselect(
                "Banking applications",
                options=available_apps,
                default=available_apps,
                key="comparison_apps",
            )

        valid_dates = data["review_date"].dropna()

        with filter_col2:
            if not valid_dates.empty:
                min_date = valid_dates.min().date()
                max_date = valid_dates.max().date()

                selected_dates = st.date_input(
                    "Review date range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                    key="comparison_dates",
                )
            else:
                selected_dates = None
                st.caption("No valid review dates are available.")

    filtered = data[
        data["app_name"].isin(selected_apps)
    ].copy()

    if (
        isinstance(selected_dates, (tuple, list))
        and len(selected_dates) == 2
    ):
        start_date, end_date = selected_dates

        filtered = filtered[
            filtered["review_date"].dt.date.between(
                start_date,
                end_date,
            )
        ]

    st.caption(
        f"Showing **{len(filtered):,}** reviews "
        f"across **{filtered['app_name'].nunique():,}** applications."
    )

    if filtered.empty:
        st.warning(
            "No reviews match the selected filters. "
            "Adjust your application or date selections."
        )
        st.stop()

    return filtered


# ============================================================
# 7. APPLICATION OVERVIEW
# ============================================================

def render_application_overview(data):

    st.subheader("Application overview")
    st.caption(
        "Understand how the collected review data is distributed "
        "across the selected banking applications."
    )

    summary = (
        data.groupby("app_name")
        .agg(
            Total_Reviews=("app_name", "size"),
            Average_Rating=("rating", "mean"),
            Rated_Reviews=("rating", "count"),
            Classified_Reviews=(
                "category",
                lambda values: values.isin(CATEGORIES).sum(),
            ),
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

    summary["Review Share (%)"] = (
        summary["Total Reviews"] / total_reviews * 100
    )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("**Review volume by application**")

        st.bar_chart(
            summary.set_index("Application")[["Total Reviews"]]
        )

    with chart_col2:
        st.markdown("**Share of collected reviews**")

        st.bar_chart(
            summary.set_index("Application")[["Review Share (%)"]]
        )

    st.markdown("**Application performance summary**")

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
        "Review share represents each application's proportion of "
        "the selected dataset. It does not represent market share "
        "or total customer population."
    )


# ============================================================
# 8. CUSTOMER RATING COMPARISON
# ============================================================

def render_rating_comparison(data):

    st.subheader("Customer rating comparison")
    st.caption(
        "Compare average star ratings and the distribution "
        "of customer ratings across applications."
    )

    ratings = valid_rating_data(data)

    if ratings.empty:
        st.info(
            "No valid customer ratings are available "
            "for the selected filters."
        )
        return

    average_ratings = (
        ratings.groupby("app_name")["rating"]
        .mean()
        .sort_values(ascending=False)
    )

    rating_counts = pd.crosstab(
        ratings["app_name"],
        ratings["rating"],
    )

    rating_counts = rating_counts.reindex(
        columns=[1, 2, 3, 4, 5],
        fill_value=0,
    )

    rating_counts.columns = RATING_COLUMNS

    rating_percentages = percentage_by_row(rating_counts)

    def classify_rating(value):
        if value >= 4:
            return "Positive"
        if value == 3:
            return "Neutral"
        return "Negative"

    ratings["Rating Sentiment"] = (
        ratings["rating"].apply(classify_rating)
    )

    group_counts = pd.crosstab(
        ratings["app_name"],
        ratings["Rating Sentiment"],
    )

    group_counts = group_counts.reindex(
        columns=RATING_GROUPS,
        fill_value=0,
    )

    group_percentages = percentage_by_row(group_counts)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("**Average customer rating**")

        st.bar_chart(
            average_ratings.rename("Average Rating")
        )

    with chart_col2:
        st.markdown("**Rating distribution**")

        st.bar_chart(rating_counts)

    st.markdown("**Rating distribution within each application (%)**")

    st.bar_chart(rating_percentages)

    st.markdown("**Positive, neutral and negative ratings**")

    st.caption(
        "Positive: 4–5 stars | Neutral: 3 stars | Negative: 1–2 stars"
    )

    st.bar_chart(group_percentages)

    summary = (
        ratings.groupby("app_name")["rating"]
        .agg(
            Rated_Reviews="count",
            Average_Rating="mean",
            Median_Rating="median",
        )
        .join(group_percentages)
        .reset_index()
        .rename(
            columns={
                "app_name": "Application",
                "Rated_Reviews": "Rated Reviews",
                "Average_Rating": "Average Rating",
                "Median_Rating": "Median Rating",
                "Positive": "Positive (%)",
                "Neutral": "Neutral (%)",
                "Negative": "Negative (%)",
            }
        )
        .sort_values("Average Rating", ascending=False)
    )

    st.markdown("**Application rating summary**")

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

    if not summary.empty:
        highest = summary.iloc[0]
        lowest = summary.iloc[-1]

        finding_col1, finding_col2 = st.columns(2)

        finding_col1.metric(
            "Highest average rating",
            highest["Application"],
            f"{highest['Average Rating']:.2f} / 5",
        )

        finding_col2.metric(
            "Lowest average rating",
            lowest["Application"],
            f"{lowest['Average Rating']:.2f} / 5",
        )

    st.caption(
        "Rating sentiment is derived from star ratings and is separate "
        "from text-based sentiment analysis. Only ratings from 1 to 5 "
        "are included."
    )


# ============================================================
# 9. CUSTOMER SENTIMENT COMPARISON
# ============================================================

def render_sentiment_comparison(data):

    st.subheader("Customer sentiment comparison")
    st.caption(
        "Compare positive, neutral and negative text sentiment "
        "across the selected banking applications."
    )

    sentiments = sentiment_data(data)

    if sentiments.empty:
        st.info(
            "No valid text-based sentiment results are available "
            "for the selected filters."
        )
        return

    counts = pd.crosstab(
        sentiments["app_name"],
        sentiments["sentiment_text"],
    )

    counts = counts.reindex(
        columns=VALID_SENTIMENTS,
        fill_value=0,
    )

    counts.columns = ["Positive", "Neutral", "Negative"]

    percentages = percentage_by_row(counts)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("**Customer sentiment distribution**")
        st.bar_chart(counts)

    with chart_col2:
        st.markdown("**Sentiment distribution within each application (%)**")
        st.bar_chart(percentages)

    score_data = sentiments.dropna(
        subset=["sentiment_score"]
    )

    st.markdown("**Average text sentiment score**")

    if score_data.empty:
        average_scores = pd.Series(
            dtype="float64",
            name="Average Sentiment Score",
        )

        st.info("No valid sentiment scores are available.")

    else:
        average_scores = (
            score_data.groupby("app_name")["sentiment_score"]
            .mean()
            .sort_values(ascending=False)
        )

        st.bar_chart(
            average_scores.rename("Average Sentiment Score")
        )

    summary = counts.copy()

    summary["Total Reviews"] = counts.sum(axis=1)
    summary["Positive (%)"] = percentages["Positive"]
    summary["Neutral (%)"] = percentages["Neutral"]
    summary["Negative (%)"] = percentages["Negative"]
    summary["Average Sentiment Score"] = average_scores

    summary = (
        summary.reset_index()
        .rename(columns={"app_name": "Application"})
    )

    st.markdown("**Application sentiment summary**")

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

    finding_col1, finding_col2 = st.columns(2)

    finding_col1.metric(
        "Highest positive sentiment",
        percentages["Positive"].idxmax(),
        f"{percentages['Positive'].max():.2f}%",
    )

    finding_col2.metric(
        "Highest negative sentiment",
        percentages["Negative"].idxmax(),
        f"{percentages['Negative'].max():.2f}%",
    )

    st.caption(
        "Text sentiment uses existing VADER results and is distinct "
        "from rating-based sentiment. These descriptive results "
        "do not establish causation."
    )


# ============================================================
# 10. CUSTOMER ISSUE COMPARISON
# ============================================================

def render_issue_comparison(data):

    st.subheader("Customer issue comparison")
    st.caption(
        "Identify the most frequently reported customer feedback "
        "categories and compare their distribution across applications."
    )

    categories = category_data(data)

    if categories.empty:
        st.info(
            "No valid category assignments are available "
            "for the selected filters."
        )
        return

    counts = pd.crosstab(
        categories["app_name"],
        categories["category"],
    )

    counts = counts.reindex(
        columns=CATEGORIES,
        fill_value=0,
    )

    percentages = percentage_by_row(counts)

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.markdown("**Customer issue distribution**")
        st.bar_chart(counts)

    with chart_col2:
        st.markdown("**Category distribution within each application (%)**")
        st.bar_chart(percentages)

    count_summary = (
        counts.reset_index()
        .melt(
            id_vars="app_name",
            var_name="Category",
            value_name="Review Count",
        )
        .rename(columns={"app_name": "Application"})
    )

    percentage_summary = (
        percentages.reset_index()
        .melt(
            id_vars="app_name",
            var_name="Category",
            value_name="Percentage (%)",
        )
        .rename(columns={"app_name": "Application"})
    )

    comparison_summary = count_summary.merge(
        percentage_summary,
        on=["Application", "Category"],
        how="left",
    )

    st.markdown("**Application category comparison**")

    format_dataframe(
        comparison_summary,
        {
            "Review Count": "{:,.0f}",
            "Percentage (%)": "{:.2f}%",
        },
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
                "Percentage (%)": percentages.loc[
                    app_name,
                    leading_category,
                ],
            }
        )

    st.markdown("**Most reported customer issue per application**")

    format_dataframe(
        pd.DataFrame(leading_rows),
        {
            "Review Count": "{:,.0f}",
            "Percentage (%)": "{:.2f}%",
        },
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

    st.markdown("**Common customer issues across applications**")

    format_dataframe(
        common_issues,
        {
            "Applications Reporting Category": "{:,.0f}",
            "Total Reviews": "{:,.0f}",
        },
    )

    finding_col1, finding_col2 = st.columns(2)

    total_category_counts = counts.sum(axis=0)

    finding_col1.metric(
        "Most reported category overall",
        total_category_counts.idxmax(),
        f"{total_category_counts.max():,} reviews",
    )

    finding_col2.metric(
        "Most widespread category",
        category_presence.idxmax(),
        f"{category_presence.max()} applications",
    )

    st.caption(
        "Category percentages use each application's classified reviews "
        "as the denominator. A category appearing in several applications "
        "does not necessarily indicate the same cause or severity."
    )


# ============================================================
# 11. APPLICATION PERFORMANCE TRENDS
# ============================================================

def render_performance_trends(data):

    st.subheader("Application performance trends")
    st.caption(
        "Explore monthly changes in review activity, customer ratings "
        "and positive text sentiment."
    )

    trends = data.dropna(
        subset=["review_date"]
    ).copy()

    if trends.empty:
        st.info(
            "No valid review dates are available "
            "for the selected filters."
        )
        return

    trends["Review Month"] = (
        trends["review_date"]
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    st.markdown("**Monthly review volume**")

    monthly_volume = (
        trends.groupby(["Review Month", "app_name"])
        .size()
        .unstack(fill_value=0)
        .sort_index()
    )

    st.line_chart(monthly_volume)

    rating_trends = valid_rating_data(trends)

    st.markdown("**Monthly average customer rating**")

    if rating_trends.empty:

        monthly_ratings = pd.DataFrame()

        st.info(
            "No valid customer ratings are available "
            "for monthly comparison."
        )

    else:

        monthly_ratings = (
            rating_trends.groupby(
                ["Review Month", "app_name"]
            )["rating"]
            .mean()
            .unstack()
            .sort_index()
        )

        st.line_chart(monthly_ratings)

    sentiment_trends = sentiment_data(trends)

    st.markdown("**Monthly positive text sentiment**")

    if sentiment_trends.empty:

        monthly_positive = pd.DataFrame()

        st.info(
            "No valid text sentiment results are available "
            "for monthly comparison."
        )

    else:

        sentiment_trends = sentiment_trends.copy()

        sentiment_trends["Is Positive"] = (
            sentiment_trends["sentiment_text"] == "positive"
        ).astype(int)

        monthly_positive = (
            sentiment_trends.groupby(
                ["Review Month", "app_name"]
            )["Is Positive"]
            .mean()
            .mul(100)
            .unstack()
            .sort_index()
        )

        st.line_chart(monthly_positive)

    volume_summary = (
        trends.groupby(["Review Month", "app_name"])
        .size()
        .rename("Review Count")
    )

    if rating_trends.empty:

        rating_summary = pd.Series(
            dtype="float64",
            name="Average Rating",
        )

    else:

        rating_summary = (
            rating_trends.groupby(
                ["Review Month", "app_name"]
            )["rating"]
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
            sentiment_trends.groupby(
                ["Review Month", "app_name"]
            )["Is Positive"]
            .mean()
            .mul(100)
            .rename("Positive Sentiment (%)")
        )

    monthly_summary = pd.concat(
        [
            volume_summary,
            rating_summary,
            sentiment_summary,
        ],
        axis=1,
    ).reset_index().rename(
        columns={
            "Review Month": "Month",
            "app_name": "Application",
        }
    )

    st.markdown("**Monthly performance summary**")

    format_dataframe(
        monthly_summary,
        {
            "Review Count": "{:,.0f}",
            "Average Rating": "{:.2f}",
            "Positive Sentiment (%)": "{:.2f}%",
        },
    )

    st.metric(
        "Months covered",
        f"{trends['Review Month'].nunique():,}",
    )

    st.caption(
        "Monthly metrics use records with valid dates and the relevant "
        "measurements. Missing ratings or sentiment values are excluded "
        "from their respective calculations. Trends do not establish causation."
    )


# ============================================================
# 12. KEY COMPARISON INSIGHTS
# ============================================================

def render_comparison_insights(data):

    st.subheader("Key comparison insights")
    st.caption(
        "A concise summary of the main differences in customer "
        "feedback across the selected applications."
    )

    results = []

    # Review volume
    review_volumes = data["app_name"].value_counts()

    if not review_volumes.empty:

        add_insight(
            results,
            "Review Volume",
            review_volumes.idxmax(),
            (
                f"{review_volumes.max():,} reviews "
                "in the selected dataset."
            ),
        )

    # Average rating
    ratings = valid_rating_data(data)

    if not ratings.empty:

        average_ratings = (
            ratings.groupby("app_name")["rating"].mean()
        )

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
            (
                f"{distribution.loc[positive_app, 'positive']:.2f}% "
                "of valid text sentiment results."
            ),
        )

        add_insight(
            results,
            "Highest Negative Sentiment",
            negative_app,
            (
                f"{distribution.loc[negative_app, 'negative']:.2f}% "
                "of valid text sentiment results."
            ),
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
                    "Percentage (%)": (
                        app_counts.max() / app_counts.sum()
                    ) * 100,
                }
            )

        st.markdown("**Leading customer issue per application**")

        format_dataframe(
            pd.DataFrame(leading_rows),
            {
                "Review Count": "{:,.0f}",
                "Percentage (%)": "{:.2f}%",
            },
        )

    st.markdown("**Overall comparison findings**")

    if results:
        format_dataframe(pd.DataFrame(results))
    else:
        st.info(
            "There is insufficient valid information "
            "to generate comparative findings."
        )

    with st.expander("How to interpret these findings"):

        st.markdown(
            """
            - Higher review volumes indicate greater representation in
              the collected dataset, not necessarily a larger customer base.
            - Average ratings and sentiment percentages should be interpreted
              alongside the number of reviews available for each application.
            - Rating-based sentiment and text-based sentiment are different
              measurements and should not be treated as interchangeable.
            - Category percentages describe the distribution of classified
              reviews, not necessarily the severity of an issue.
            - These findings describe observed customer feedback and do not
              establish the underlying causes of satisfaction or dissatisfaction.
            """
        )

    st.caption(
        "Findings are recalculated using the active dataset and selected "
        "filters. Missing measurements are excluded from their respective comparisons."
    )


# ============================================================
# 13. FOOTER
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

    reviews = load_comparison_data()

    # Identify the currently selected dataset.
    selected_mode = st.session_state.get(
        "dataset_mode",
        "Historical Reviews",
    )

    # Handle an empty dataset.
    if reviews.empty:

        if selected_mode == "New Uploaded Reviews":
            st.info(
                "There are no published reviews available yet. "
                "Upload, process and publish a CSV file through "
                "the CSV Upload page."
            )

        else:
            st.warning(
                "No historical application comparison records are available."
            )

        st.stop()

    # Standard page header
    render_page_header()

    # Shared filters
    filtered_reviews = apply_comparison_filters(reviews)

    # KPI metrics respond to the shared application and date filters
    render_comparison_metrics(filtered_reviews)

    st.divider()

    # Dashboard sections
    (
        overview_tab,
        ratings_tab,
        sentiment_tab,
        categories_tab,
        trends_tab,
        insights_tab,
    ) = st.tabs(
        [
            "Overview",
            "Ratings",
            "Sentiment",
            "Categories",
            "Trends",
            "Insights",
        ]
    )

    with overview_tab:
        render_application_overview(filtered_reviews)

    with ratings_tab:
        render_rating_comparison(filtered_reviews)

    with sentiment_tab:
        render_sentiment_comparison(filtered_reviews)

    with categories_tab:
        render_issue_comparison(filtered_reviews)

    with trends_tab:
        render_performance_trends(filtered_reviews)

    with insights_tab:
        render_comparison_insights(filtered_reviews)

    render_footer()


if __name__ == "__main__":
    main()



"""
Sauti Insights - Sentiment Dashboard

Analyse customer sentiment across digital banking applications
using rating-based and text-based sentiment measurements.

Dashboard sections:
1. Sentiment Overview
2. Sentiment Distributions
3. Rating vs Text Sentiment Comparison
4. Sentiment Trends Over Time
5. Sentiment Data Quality
"""

from pathlib import Path
import sys

import pandas as pd
import streamlit as st


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"

# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sauti Insights | Sentiment Dashboard",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# 3. APPLICATION UTILITIES
# ==================================================
from src.deployment.dataset_manager import (
    get_active_dataset,
    render_dataset_selector,
)

from app.utils.ui import (
    apply_app_style,
    render_sidebar,
    render_metric_card,
)

# ==================================================
# 4. GLOBAL STYLING AND NAVIGATION
# ==================================================

apply_app_style()
render_sidebar()
render_dataset_selector()


# ==================================================
# 5. PAGE-SPECIFIC STYLING
# ==================================================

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



# ==================================================
# 6. PAGE HEADER
# ==================================================

st.html(
    """
    <div class="page-header">

        <div class="page-eyebrow">
            CUSTOMER EXPERIENCE ANALYTICS
        </div>

        <h1 class="page-title">
            Sentiment Dashboard
        </h1>

        <p class="page-description">
            Understand customer satisfaction and dissatisfaction
            across Kenya's digital banking applications through
            rating-based and text-based sentiment analysis.
        </p>

    </div>
    """
)

# ==================================================
# 7. LOAD ACTIVE DATASET
# ==================================================

try:
    reviews = get_active_dataset()

except Exception as exc:
    st.error(
        "Unable to load the selected review dataset. "
        "Please check the dataset configuration."
    )

    with st.expander("Technical error details"):
        st.exception(exc)

    st.stop()

# Keep the original selected dataset size for the filter summary.
dataset_total = len(reviews)

# ==================================================
# 8. VERIFY EXPECTED DATA STRUCTURE
# ==================================================

EXPECTED_COLUMNS = [
    "review_id",
    "app_name",
    "review_text",
    "rating",
    "review_date",
    "sentiment_rating",
    "sentiment_text",
    "sentiment_score",
]

missing_columns = [
    column
    for column in EXPECTED_COLUMNS
    if column not in reviews.columns
]

if missing_columns:

    st.error(
        f"Missing required sentiment columns: {missing_columns}"
    )

    st.stop()


# Check which dataset is currently selected.
selected_mode = st.session_state.get(
    "dataset_mode",
    "Historical Reviews",
)


# Handle empty datasets.
if reviews.empty:

    if selected_mode == "New Uploaded Reviews":
        st.info(
            "There are no published reviews available yet. "
            "Upload, process and publish a CSV file through "
            "the CSV Upload page."
        )

    else:
        st.warning(
            "No historical sentiment records are currently available."
        )

    st.stop()


# ==================================================
# 9. DATA PREPARATION
# ==================================================

reviews = reviews.copy()

reviews["review_date"] = pd.to_datetime(
    reviews["review_date"],
    errors="coerce",
)

reviews["rating"] = pd.to_numeric(
    reviews["rating"],
    errors="coerce",
)

reviews["sentiment_score"] = pd.to_numeric(
    reviews["sentiment_score"],
    errors="coerce",
)

reviews["sentiment_rating"] = (
    reviews["sentiment_rating"]
    .astype("string")
    .str.strip()
    .str.lower()
)

reviews["sentiment_text"] = (
    reviews["sentiment_text"]
    .astype("string")
    .str.strip()
    .str.lower()
)

reviews["app_name"] = (
    reviews["app_name"].fillna("Unknown")
)


# ==================================================
# 10. GLOBAL DASHBOARD FILTERS
# ==================================================

st.markdown(
    '<div class="section-heading">Dashboard Filters</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Filter customer sentiment by banking application
        and review period. All dashboard sections update
        based on your selections.
    </div>
    """,
    unsafe_allow_html=True,
)


with st.container(border=True):

    filter_col1, filter_col2 = st.columns(
        2,
        gap="large",
    )

    # ----------------------------------------------
    # BANKING APPLICATION FILTER
    # ----------------------------------------------

    with filter_col1:

        app_options = sorted(
            reviews["app_name"].unique().tolist()
        )

        selected_apps = st.multiselect(
            "Banking Application",
            options=app_options,
            default=app_options,
            placeholder="Select banking applications",
            help="Select one or more banking applications.",
            key="sentiment_app_filter",
        )

    # ----------------------------------------------
    # REVIEW DATE FILTER
    # ----------------------------------------------

    with filter_col2:

        valid_dates = reviews["review_date"].dropna()

        if not valid_dates.empty:

            min_date = valid_dates.min().date()
            max_date = valid_dates.max().date()

            selected_dates = st.date_input(
                "Review Date Range",
                value=(min_date, max_date),
                min_value=min_date,
                max_value=max_date,
                format="YYYY-MM-DD",
                key="sentiment_date_filter",
                help="Select the period to include in sentiment analysis.",
            )

        else:

            selected_dates = None

            st.warning(
                "No valid review dates are available for date filtering."
            )


# ==================================================
# 11. APPLY GLOBAL FILTERS
# ==================================================

filtered_reviews = reviews.copy()

# ----------------------------------------------
# APPLICATION FILTER
# ----------------------------------------------

if selected_apps:

    filtered_reviews = filtered_reviews[
        filtered_reviews["app_name"].isin(selected_apps)
    ]

else:

    filtered_reviews = filtered_reviews.iloc[0:0]


# ----------------------------------------------
# DATE FILTER
# ----------------------------------------------

if selected_dates is not None:

    if isinstance(selected_dates, (tuple, list)):

        if len(selected_dates) == 2:

            start_date, end_date = selected_dates

        elif len(selected_dates) == 1:

            start_date = end_date = selected_dates[0]

        else:

            start_date = end_date = None

    else:

        start_date = end_date = selected_dates

    if start_date is not None and end_date is not None:

        filtered_reviews = filtered_reviews[
            filtered_reviews["review_date"].dt.date.between(
                start_date,
                end_date,
            )
        ]


# ----------------------------------------------
# USE FILTERED DATA FOR ALL ANALYSIS
# ----------------------------------------------

reviews = filtered_reviews.copy()

if reviews.empty:

    st.warning(
        "No reviews match your selected filters. "
        "Please adjust the banking application or date range."
    )

    st.stop()


# ----------------------------------------------
# FILTER SUMMARY
# ----------------------------------------------

st.caption(
    f"Showing **{len(reviews):,}** of "
    f"**{dataset_total:,}** reviews in the selected dataset "
    "based on the selected filters."
)

st.divider()


# ==================================================
# 10. SENTIMENT VALIDATION
# ==================================================

VALID_SENTIMENTS = [
    "positive",
    "neutral",
    "negative",
]

invalid_rating_sentiment = (
    reviews["sentiment_rating"].notna()
    & ~reviews["sentiment_rating"].isin(VALID_SENTIMENTS)
)

invalid_text_sentiment = (
    reviews["sentiment_text"].notna()
    & ~reviews["sentiment_text"].isin(VALID_SENTIMENTS)
)

invalid_rating_count = int(invalid_rating_sentiment.sum())
invalid_text_count = int(invalid_text_sentiment.sum())

if invalid_rating_count or invalid_text_count:

    with st.expander("Sentiment validation warnings"):

        if invalid_rating_count:

            st.warning(
                f"{invalid_rating_count:,} records have "
                "unrecognized rating-based sentiment values."
            )

        if invalid_text_count:

            st.warning(
                f"{invalid_text_count:,} records have "
                "unrecognized text-based sentiment values."
            )


# ==================================================
# 11. CALCULATE SENTIMENT OVERVIEW
# ==================================================

total_reviews = len(reviews)

text_sentiment = reviews["sentiment_text"].dropna()

text_sentiment_counts = (
    text_sentiment
    .value_counts()
    .reindex(VALID_SENTIMENTS, fill_value=0)
)

text_sentiment_total = int(text_sentiment_counts.sum())

if text_sentiment_total > 0:

    positive_percentage = (
        text_sentiment_counts["positive"]
        / text_sentiment_total
    ) * 100

    negative_percentage = (
        text_sentiment_counts["negative"]
        / text_sentiment_total
    ) * 100

else:

    positive_percentage = 0
    negative_percentage = 0


average_sentiment_score = reviews["sentiment_score"].mean()


# ==================================================
# 12. SENTIMENT DISTRIBUTION PREPARATION
# ==================================================

# Rating-based sentiment

rating_sentiment_counts = (
    reviews["sentiment_rating"]
    .dropna()
    .value_counts()
    .reindex(VALID_SENTIMENTS, fill_value=0)
)

rating_total = int(rating_sentiment_counts.sum())

rating_distribution = pd.DataFrame({
    "Sentiment": VALID_SENTIMENTS,
    "Reviews": [
        rating_sentiment_counts[sentiment]
        for sentiment in VALID_SENTIMENTS
    ],
})

if rating_total > 0:

    rating_distribution["Percentage"] = (
        rating_distribution["Reviews"] / rating_total
    ) * 100

else:

    rating_distribution["Percentage"] = 0.0


# Text-based sentiment

text_sentiment_distribution = pd.DataFrame({
    "Sentiment": VALID_SENTIMENTS,
    "Reviews": [
        text_sentiment_counts[sentiment]
        for sentiment in VALID_SENTIMENTS
    ],
})

if text_sentiment_total > 0:

    text_sentiment_distribution["Percentage"] = (
        text_sentiment_distribution["Reviews"]
        / text_sentiment_total
    ) * 100

else:

    text_sentiment_distribution["Percentage"] = 0.0


# ==================================================
# 13. SENTIMENT COMPARISON PREPARATION
# ==================================================

comparison_data = reviews[
    [
        "review_id",
        "app_name",
        "review_text",
        "rating",
        "sentiment_rating",
        "sentiment_text",
    ]
].dropna(
    subset=["sentiment_rating", "sentiment_text"]
).copy()


if not comparison_data.empty:

    comparison_data["sentiment_agreement"] = (
        comparison_data["sentiment_rating"]
        == comparison_data["sentiment_text"]
    )

    paired_reviews = len(comparison_data)

    agreement_count = int(
        comparison_data["sentiment_agreement"].sum()
    )

    disagreement_count = (
        paired_reviews - agreement_count
    )

    agreement_percentage = (
        agreement_count / paired_reviews
    ) * 100

    disagreement_percentage = (
        disagreement_count / paired_reviews
    ) * 100

    sentiment_matrix = pd.crosstab(
        comparison_data["sentiment_rating"],
        comparison_data["sentiment_text"],
    )

    sentiment_matrix = sentiment_matrix.reindex(
        index=VALID_SENTIMENTS,
        columns=VALID_SENTIMENTS,
        fill_value=0,
    )

    agreement_distribution = pd.DataFrame({
        "Comparison": [
            "Agreement",
            "Disagreement",
        ],
        "Reviews": [
            agreement_count,
            disagreement_count,
        ],
    })

    disagreement_data = comparison_data[
        ~comparison_data["sentiment_agreement"]
    ].copy()

else:

    paired_reviews = 0
    agreement_count = 0
    disagreement_count = 0
    agreement_percentage = 0
    disagreement_percentage = 0

    sentiment_matrix = pd.DataFrame(
        0,
        index=VALID_SENTIMENTS,
        columns=VALID_SENTIMENTS,
    )

    agreement_distribution = pd.DataFrame({
        "Comparison": ["Agreement", "Disagreement"],
        "Reviews": [0, 0],
    })

    disagreement_data = comparison_data.copy()


# ==================================================
# 14. SENTIMENT TREND PREPARATION
# ==================================================

trend_data = reviews.dropna(
    subset=["review_date"]
).copy()


# Monthly review volume

monthly_volume = (
    trend_data
    .set_index("review_date")
    .resample("MS")
    .size()
    .rename("Review Volume")
)


# Monthly text-based sentiment

text_trend_data = trend_data.dropna(
    subset=["sentiment_text"]
).copy()

monthly_text_counts = pd.DataFrame()

if not text_trend_data.empty:

    monthly_text_counts = (
        text_trend_data
        .groupby([
            pd.Grouper(key="review_date", freq="MS"),
            "sentiment_text",
        ])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=VALID_SENTIMENTS, fill_value=0)
        .sort_index()
    )

monthly_text_percentages = pd.DataFrame()

if not monthly_text_counts.empty:

    monthly_text_percentages = (
        monthly_text_counts
        .div(monthly_text_counts.sum(axis=1), axis=0)
        .mul(100)
    )


# Monthly rating-based sentiment

rating_trend_data = trend_data.dropna(
    subset=["sentiment_rating"]
).copy()

monthly_rating_counts = pd.DataFrame()

if not rating_trend_data.empty:

    monthly_rating_counts = (
        rating_trend_data
        .groupby([
            pd.Grouper(key="review_date", freq="MS"),
            "sentiment_rating",
        ])
        .size()
        .unstack(fill_value=0)
        .reindex(columns=VALID_SENTIMENTS, fill_value=0)
        .sort_index()
    )

monthly_rating_percentages = pd.DataFrame()

if not monthly_rating_counts.empty:

    monthly_rating_percentages = (
        monthly_rating_counts
        .div(monthly_rating_counts.sum(axis=1), axis=0)
        .mul(100)
    )


# ==================================================
# 15. DASHBOARD NAVIGATION
# ==================================================

st.markdown(
    '<div class="section-heading">Explore Sentiment Analytics</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Navigate through customer sentiment, distribution patterns,
        sentiment agreement and changes over time.
    </div>
    """,
    unsafe_allow_html=True,
)

overview_tab, distribution_tab, comparison_tab, trends_tab, quality_tab = (
    st.tabs([
        "Overview",
        "Distributions",
        "Comparison",
        "Trends",
        "Data Quality",
    ])
)


# ==================================================
# TAB 1: SENTIMENT OVERVIEW
# ==================================================

with overview_tab:

    st.markdown(
        '<div class="section-heading">Customer Sentiment Overview</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            A high-level summary of customer satisfaction and
            dissatisfaction across all reviews in the selected dataset.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ----------------------------------------------
    # KPI CARDS
    # ----------------------------------------------

    metric_cols = st.columns(4, gap="medium")

    render_metric_card(
        metric_cols[0],
        "Total Reviews",
        f"{total_reviews:,}",
        "All reviews in the selected dataset",
    )

    render_metric_card(
        metric_cols[1],
        "Positive Sentiment",
        f"{positive_percentage:.1f}%",
        "Based on available text sentiment labels",
    )

    render_metric_card(
        metric_cols[2],
        "Negative Sentiment",
        f"{negative_percentage:.1f}%",
        "Based on available text sentiment labels",
    )

    render_metric_card(
        metric_cols[3],
        "Average Sentiment Score",
        (
            f"{average_sentiment_score:.3f}"
            if pd.notna(average_sentiment_score)
            else "N/A"
        ),
        "Mean VADER compound score",
    )

    st.caption(
        "VADER compound scores generally range from -1 to +1. "
        "Positive and negative percentages use available "
        "text-based sentiment labels."
    )

    st.divider()

   
# ----------------------------------------------
# SENTIMENT MEASUREMENT EXPLANATION
# ----------------------------------------------

st.markdown("#### Understanding Sentiment Measurements")

left, right = st.columns(2, gap="medium")

with left:

    st.html(
        """
        <div class="insight-card">
            <div class="insight-title">
                Rating-Based Sentiment
            </div>

            <div class="insight-description">
                Sentiment inferred from customer star ratings.
                It provides an indication of how customers
                evaluate their overall experience with
                the banking applications.
            </div>
        </div>
        """
    )

with right:

    st.html(
        """
        <div class="insight-card">
            <div class="insight-title">
                Text-Based Sentiment
            </div>

            <div class="insight-description">
                Sentiment detected from the language and
                expressions used in written customer reviews.
                It provides insight into the tone of customer
                feedback.
            </div>
        </div>
        """
    )

# ==================================================
# TAB 2: SENTIMENT DISTRIBUTIONS
# ==================================================

with distribution_tab:

    st.markdown(
        '<div class="section-heading">Sentiment Distributions</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            Examine how customer feedback is classified through
            star ratings and written review sentiment.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ----------------------------------------------
    # RATING-BASED SENTIMENT
    # ----------------------------------------------

    st.markdown("#### Rating-Based Sentiment")

    st.caption(
        "Sentiment inferred from customer star ratings."
    )

    if rating_total > 0:

        chart_col, table_col = st.columns(
            [1.5, 1],
            gap="large",
        )

        with chart_col:

            st.markdown("**Number of reviews by sentiment**")

            st.bar_chart(
                rating_distribution.set_index("Sentiment")[["Reviews"]],
                color="#2589D5",
                horizontal=True,
            )

        with table_col:

            st.markdown("**Sentiment breakdown**")

            st.dataframe(
                rating_distribution,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Reviews": st.column_config.NumberColumn(
                        "Reviews",
                        format="%d",
                    ),
                    "Percentage": st.column_config.NumberColumn(
                        "Percentage",
                        format="%.1f%%",
                    ),
                },
            )

    else:

        st.info(
            "No rating-based sentiment data is available."
        )

    st.divider()

    # ----------------------------------------------
    # TEXT-BASED SENTIMENT
    # ----------------------------------------------

    st.markdown("#### Text-Based Sentiment")

    st.caption(
        "Sentiment detected from the language and expressions "
        "used in customer reviews."
    )

    if text_sentiment_total > 0:

        chart_col, table_col = st.columns(
            [1.5, 1],
            gap="large",
        )

        with chart_col:

            st.markdown("**Number of reviews by sentiment**")

            st.bar_chart(
                text_sentiment_distribution.set_index(
                    "Sentiment"
                )[["Reviews"]],
                color="#08B99C",
                horizontal=True,
            )

        with table_col:

            st.markdown("**Sentiment breakdown**")

            st.dataframe(
                text_sentiment_distribution,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Reviews": st.column_config.NumberColumn(
                        "Reviews",
                        format="%d",
                    ),
                    "Percentage": st.column_config.NumberColumn(
                        "Percentage",
                        format="%.1f%%",
                    ),
                },
            )

    else:

        st.info(
            "No text-based sentiment data is available."
        )


# ==================================================
# TAB 3: RATING VS TEXT COMPARISON
# ==================================================

with comparison_tab:

    st.markdown(
        '<div class="section-heading">Rating vs Text Sentiment</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            Investigate whether sentiment inferred from star ratings
            agrees with sentiment detected from written reviews.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if comparison_data.empty:

        st.info(
            "There are no reviews with both rating-based "
            "and text-based sentiment available."
        )

    else:

        # ------------------------------------------
        # AGREEMENT METRICS
        # ------------------------------------------

        st.markdown("#### Overall Sentiment Agreement")

        metric_cols = st.columns(3, gap="medium")

        metric_cols[0].metric(
            "Reviews Compared",
            f"{paired_reviews:,}",
        )

        metric_cols[1].metric(
            "Sentiment Agreement",
            f"{agreement_percentage:.1f}%",
        )

        metric_cols[2].metric(
            "Sentiment Disagreement",
            f"{disagreement_percentage:.1f}%",
        )

        st.caption(
            "Agreement means both methods assigned the same "
            "sentiment label. Only reviews with both labels "
            "are included."
        )

        st.divider()

        # ------------------------------------------
        # AGREEMENT MATRIX
        # ------------------------------------------

        st.markdown("#### Sentiment Agreement Matrix")

        st.caption(
            "Rows represent rating-based sentiment, while "
            "columns represent text-based sentiment."
        )

        st.dataframe(
            sentiment_matrix,
            use_container_width=True,
        )

        st.caption(
            "Values on the diagonal represent agreement. "
            "Values outside the diagonal represent disagreement."
        )

        st.divider()

        # ------------------------------------------
        # AGREEMENT DISTRIBUTION
        # ------------------------------------------

        st.markdown("#### Agreement Distribution")

        chart_col, table_col = st.columns(
            [1.5, 1],
            gap="large",
        )

        with chart_col:

            st.bar_chart(
                agreement_distribution.set_index(
                    "Comparison"
                )[["Reviews"]],
                color="#16B8C8",
                horizontal=True,
            )

        with table_col:

            st.dataframe(
                agreement_distribution,
                use_container_width=True,
                hide_index=True,
            )

        st.divider()

        # ------------------------------------------
        # DISAGREEMENT EXPLORATION
        # ------------------------------------------

        st.markdown("#### Reviews with Conflicting Sentiment")

        st.caption(
            "Investigate reviews where star-rating sentiment "
            "differs from sentiment detected in written feedback."
        )

        if disagreement_data.empty:

            st.success(
                "No sentiment disagreements were found "
                "among the available paired reviews."
            )

        else:

            display_disagreements = (
                disagreement_data.rename(
                    columns={
                        "sentiment_rating": "Rating Sentiment",
                        "sentiment_text": "Text Sentiment",
                        "review_text": "Customer Review",
                        "app_name": "Banking Application",
                        "rating": "Star Rating",
                    }
                )
            )

            st.dataframe(
                display_disagreements[
                    [
                        "Banking Application",
                        "Customer Review",
                        "Star Rating",
                        "Rating Sentiment",
                        "Text Sentiment",
                    ]
                ],
                use_container_width=True,
                hide_index=True,
                height=400,
            )

            st.caption(
                "These reviews provide opportunities for further "
                "investigation into differences between customer "
                "ratings and written feedback."
            )


# ==================================================
# TAB 4: SENTIMENT TRENDS
# ==================================================

with trends_tab:

    st.markdown(
        '<div class="section-heading">Sentiment Trends Over Time</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            Track monthly customer feedback activity and changes
            in positive, neutral and negative sentiment.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if trend_data.empty:

        st.info(
            "No valid review dates are available for trend analysis."
        )

    else:

        # ------------------------------------------
        # MONTHLY REVIEW VOLUME
        # ------------------------------------------

        st.markdown("#### Monthly Review Volume")

        st.caption(
            "Number of customer reviews received each month."
        )

        st.line_chart(
            monthly_volume,
            color="#2589D5",
        )

        st.divider()

        # ------------------------------------------
        # TEXT-BASED SENTIMENT TREND
        # ------------------------------------------

        st.markdown("#### Monthly Text-Based Sentiment")

        st.caption(
            "Monthly percentage of positive, neutral and negative "
            "sentiment detected from written reviews."
        )

        if monthly_text_percentages.empty:

            st.info(
                "No text-based sentiment data is available "
                "for monthly trend analysis."
            )

        else:

            st.line_chart(
                monthly_text_percentages,
            )

            st.caption(
                "Monthly percentages use available text-based "
                "sentiment labels within each month."
            )

        st.divider()

        # ------------------------------------------
        # RATING-BASED SENTIMENT TREND
        # ------------------------------------------

        st.markdown("#### Monthly Rating-Based Sentiment")

        st.caption(
            "Monthly percentage of positive, neutral and negative "
            "sentiment derived from customer ratings."
        )

        if monthly_rating_percentages.empty:

            st.info(
                "No rating-based sentiment data is available "
                "for monthly trend analysis."
            )

        else:

            st.line_chart(
                monthly_rating_percentages,
            )

            st.caption(
                "Monthly percentages use available rating-based "
                "sentiment labels within each month."
            )

        st.divider()

        # ------------------------------------------
        # MONTHLY SENTIMENT SUMMARY
        # ------------------------------------------

        with st.expander("View Monthly Sentiment Summary"):

            monthly_summary = pd.DataFrame()

            if not monthly_text_counts.empty:

                text_summary = monthly_text_counts.copy()

                text_summary.columns = [
                    f"Text - {column.title()}"
                    for column in text_summary.columns
                ]

                monthly_summary = text_summary

            if not monthly_rating_counts.empty:

                rating_summary = monthly_rating_counts.copy()

                rating_summary.columns = [
                    f"Rating - {column.title()}"
                    for column in rating_summary.columns
                ]

                monthly_summary = (
                    monthly_summary.join(
                        rating_summary,
                        how="outer",
                    )
                    if not monthly_summary.empty
                    else rating_summary
                )

            monthly_summary = (
                monthly_summary.join(
                    monthly_volume,
                    how="outer",
                )
                if not monthly_summary.empty
                else monthly_volume.to_frame()
            )

            monthly_summary.index.name = "Review Month"

            st.dataframe(
                monthly_summary.fillna(0).astype(int),
                use_container_width=True,
            )


# ==================================================
# TAB 5: SENTIMENT DATA QUALITY
# ==================================================

with quality_tab:

    st.markdown(
        '<div class="section-heading">Sentiment Data Quality</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            Examine the completeness of sentiment labels, scores
            and review dates used in the dashboard.
        </div>
        """,
        unsafe_allow_html=True,
    )

    quality_data = pd.DataFrame({
        "Data Field": [
            "Rating-Based Sentiment",
            "Text-Based Sentiment",
            "Sentiment Score",
            "Review Date",
        ],
        "Available Records": [
            reviews["sentiment_rating"].notna().sum(),
            reviews["sentiment_text"].notna().sum(),
            reviews["sentiment_score"].notna().sum(),
            reviews["review_date"].notna().sum(),
        ],
        "Missing Records": [
            reviews["sentiment_rating"].isna().sum(),
            reviews["sentiment_text"].isna().sum(),
            reviews["sentiment_score"].isna().sum(),
            reviews["review_date"].isna().sum(),
        ],
    })

    quality_data["Completeness (%)"] = (
        quality_data["Available Records"]
        / total_reviews * 100
    ).round(1)

    # ----------------------------------------------
    # DATA QUALITY SUMMARY
    # ----------------------------------------------

    quality_col1, quality_col2 = st.columns(2)

    quality_col1.metric(
        "Records Analyzed",
        f"{total_reviews:,}",
    )

    quality_col2.metric(
        "Invalid Sentiment Labels",
        f"{invalid_rating_count + invalid_text_count:,}",
    )

    st.divider()

    # ----------------------------------------------
    # COMPLETENESS TABLE
    # ----------------------------------------------

    st.markdown("#### Sentiment Field Completeness")

    st.dataframe(
        quality_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Available Records": st.column_config.NumberColumn(
                "Available Records",
                format="%d",
            ),
            "Missing Records": st.column_config.NumberColumn(
                "Missing Records",
                format="%d",
            ),
            "Completeness (%)": st.column_config.NumberColumn(
                "Completeness",
                format="%.1f%%",
            ),
        },
    )

    st.divider()

    # ----------------------------------------------
    # INVALID LABEL SUMMARY
    # ----------------------------------------------

    st.markdown("#### Sentiment Validation")

    validation_data = pd.DataFrame({
        "Sentiment Field": [
            "Rating-Based Sentiment",
            "Text-Based Sentiment",
        ],
        "Invalid Records": [
            invalid_rating_count,
            invalid_text_count,
        ],
    })

    st.dataframe(
        validation_data,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Valid sentiment labels are positive, neutral and negative. "
        "Missing values and unrecognized labels are reported separately."
    )


# ==================================================
# 16. FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "Sauti Insights · Customer Sentiment Analysis"
)




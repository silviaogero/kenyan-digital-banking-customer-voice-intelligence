
"""
Sauti Insights - Sentiment Dashboard

Purpose:
Analyse customer sentiment across Equity Mobile, KCB Mobile
and MCo-opCash Retail using rating-based and text-based
sentiment measurements.

Dashboard sections:
1. Sentiment Overview
2. Rating-Based Sentiment Distribution
3. Text-Based Sentiment Distribution
4. Rating vs Text Sentiment Comparison
5. Sentiment Trends Over Time
6. Sentiment Data Quality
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

from src.deployment.data import load_deployment_data
from app.utils.ui import apply_app_style, render_sidebar


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sentiment Dashboard | Sauti Insights",
    page_icon="💬",
    layout="wide"
)

apply_app_style()
render_sidebar()


# ==================================================
# 3. PAGE HEADER
# ==================================================

st.title("💬 Sentiment Dashboard")

st.write(
    """
    The Sentiment Dashboard provides an overview of customer
    satisfaction and dissatisfaction across Equity Mobile,
    KCB Mobile and MCo-opCash Retail.

    It analyses sentiment from two perspectives: customer
    star ratings and sentiment detected from written reviews.
    By examining sentiment distributions, comparing both
    methods and tracking monthly changes, the dashboard helps
    identify patterns in customer experience and feedback.
    """
)

st.divider()


# ==================================================
# 4. LOAD DEPLOYMENT DATA
# ==================================================

@st.cache_data(show_spinner="Loading sentiment data...")
def get_sentiment_data():

    return load_deployment_data()


try:

    reviews = get_sentiment_data()

except Exception as exc:

    st.error("Unable to load sentiment data.")
    st.exception(exc)
    st.stop()


# ==================================================
# 5. VERIFY EXPECTED DATA STRUCTURE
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


# ==================================================
# 6. DATA PREPARATION
# ==================================================

reviews = reviews.copy()

reviews["review_date"] = pd.to_datetime(
    reviews["review_date"],
    errors="coerce"
)

reviews["rating"] = pd.to_numeric(
    reviews["rating"],
    errors="coerce"
)

reviews["sentiment_score"] = pd.to_numeric(
    reviews["sentiment_score"],
    errors="coerce"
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
# 7. SENTIMENT DATA VALIDATION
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

if invalid_rating_sentiment.any():

    st.warning(
        f"{invalid_rating_sentiment.sum():,} records have "
        "unrecognized rating-based sentiment values."
    )

if invalid_text_sentiment.any():

    st.warning(
        f"{invalid_text_sentiment.sum():,} records have "
        "unrecognized text-based sentiment values."
    )


# ==================================================
# 8. SENTIMENT OVERVIEW
# ==================================================

st.header("1. Sentiment Overview")

st.write(
    """
    This section provides a high-level summary of customer
    sentiment across all available historical reviews.

    The positive and negative percentages are calculated
    using text-based sentiment labels, while the average
    sentiment score represents the mean VADER compound score.
    """
)

total_reviews = len(reviews)

text_sentiment = reviews["sentiment_text"].dropna()

text_sentiment_counts = (
    text_sentiment.value_counts()
    .reindex(VALID_SENTIMENTS, fill_value=0)
)

text_sentiment_total = text_sentiment_counts.sum()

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


col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Reviews",
    f"{total_reviews:,}"
)

col2.metric(
    "Positive Sentiment",
    f"{positive_percentage:.1f}%"
)

col3.metric(
    "Negative Sentiment",
    f"{negative_percentage:.1f}%"
)

col4.metric(
    "Average Sentiment Score",
    f"{average_sentiment_score:.3f}"
    if pd.notna(average_sentiment_score)
    else "N/A"
)

st.caption(
    "VADER compound scores generally range from -1 to +1. "
    "Positive and negative percentages use available "
    "text-based sentiment labels."
)

st.divider()


# ==================================================
# 9. RATING-BASED SENTIMENT DISTRIBUTION
# ==================================================

st.header("2. Rating-Based Sentiment Distribution")

st.write(
    """
    This section examines customer sentiment inferred from
    star ratings. It provides an indication of how customers
    evaluate their overall experience with the banking
    applications.
    """
)

rating_sentiment_counts = (
    reviews["sentiment_rating"]
    .dropna()
    .value_counts()
    .reindex(VALID_SENTIMENTS, fill_value=0)
)

rating_total = rating_sentiment_counts.sum()

if rating_total > 0:

    rating_distribution = pd.DataFrame({
        "Sentiment": VALID_SENTIMENTS,
        "Reviews": [
            rating_sentiment_counts[sentiment]
            for sentiment in VALID_SENTIMENTS
        ]
    })

    rating_distribution["Percentage"] = (
        rating_distribution["Reviews"] / rating_total
    ) * 100

    chart_col, table_col = st.columns([2, 1])

    with chart_col:

        st.markdown("#### Number of Reviews by Sentiment")

        st.bar_chart(
            rating_distribution.set_index("Sentiment")[["Reviews"]],
            use_container_width=True
        )

    with table_col:

        st.markdown("#### Sentiment Breakdown")

        st.dataframe(
            rating_distribution,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Sentiment": "Sentiment",
                "Reviews": st.column_config.NumberColumn(
                    "Reviews",
                    format="%d"
                ),
                "Percentage": st.column_config.NumberColumn(
                    "Percentage",
                    format="%.1f%%"
                )
            }
        )

else:

    st.info("No rating-based sentiment data is available.")

st.divider()


# ==================================================
# 10. TEXT-BASED SENTIMENT DISTRIBUTION
# ==================================================

st.header("3. Text-Based Sentiment Distribution")

st.write(
    """
    This section analyses sentiment detected from the
    language and expressions used in customer reviews.

    Unlike star ratings, text-based sentiment provides
    insight into the tone of the customer's written feedback.
    """
)

text_sentiment_distribution = pd.DataFrame({
    "Sentiment": VALID_SENTIMENTS,
    "Reviews": [
        text_sentiment_counts[sentiment]
        for sentiment in VALID_SENTIMENTS
    ]
})

if text_sentiment_total > 0:

    text_sentiment_distribution["Percentage"] = (
        text_sentiment_distribution["Reviews"]
        / text_sentiment_total
    ) * 100

    chart_col, table_col = st.columns([2, 1])

    with chart_col:

        st.markdown("#### Number of Reviews by Sentiment")

        st.bar_chart(
            text_sentiment_distribution.set_index("Sentiment")[
                ["Reviews"]
            ],
            use_container_width=True
        )

    with table_col:

        st.markdown("#### Sentiment Breakdown")

        st.dataframe(
            text_sentiment_distribution,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Sentiment": "Sentiment",
                "Reviews": st.column_config.NumberColumn(
                    "Reviews",
                    format="%d"
                ),
                "Percentage": st.column_config.NumberColumn(
                    "Percentage",
                    format="%.1f%%"
                )
            }
        )

else:

    st.info("No text-based sentiment data is available.")

st.divider()


# ==================================================
# 11. RATING VS TEXT SENTIMENT COMPARISON
# ==================================================

st.header("4. Rating vs Text Sentiment Comparison")

st.write(
    """
    This section investigates whether sentiment inferred
    from customer star ratings agrees with sentiment detected
    from written reviews.

    Comparing the two methods helps identify reviews where
    the customer's rating and written feedback communicate
    different sentiment.
    """
)

comparison_data = reviews[
    [
        "review_id",
        "app_name",
        "review_text",
        "rating",
        "sentiment_rating",
        "sentiment_text"
    ]
].dropna(
    subset=["sentiment_rating", "sentiment_text"]
).copy()


if comparison_data.empty:

    st.info(
        "There are no reviews with both rating-based "
        "and text-based sentiment available."
    )

else:

    # Identify sentiment agreement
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


    # --------------------------------------------------
    # SENTIMENT AGREEMENT METRICS
    # --------------------------------------------------

    st.markdown("#### Overall Agreement")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Reviews Compared",
        f"{paired_reviews:,}"
    )

    col2.metric(
        "Sentiment Agreement",
        f"{agreement_percentage:.1f}%"
    )

    col3.metric(
        "Sentiment Disagreement",
        f"{disagreement_percentage:.1f}%"
    )

    st.caption(
        "Agreement means both methods assigned the same "
        "sentiment label. Only reviews with both labels "
        "are included."
    )

    st.divider()


    # --------------------------------------------------
    # SENTIMENT AGREEMENT MATRIX
    # --------------------------------------------------

    st.markdown("#### Sentiment Agreement Matrix")

    st.write(
        """
        The matrix compares rating-based sentiment against
        text-based sentiment. Rows represent rating sentiment,
        while columns represent text sentiment.
        """
    )

    sentiment_matrix = pd.crosstab(
        comparison_data["sentiment_rating"],
        comparison_data["sentiment_text"]
    )

    sentiment_matrix = sentiment_matrix.reindex(
        index=VALID_SENTIMENTS,
        columns=VALID_SENTIMENTS,
        fill_value=0
    )

    st.dataframe(
        sentiment_matrix,
        use_container_width=True
    )

    st.caption(
        "Values on the diagonal represent agreement. "
        "Values outside the diagonal represent disagreement."
    )

    st.divider()


    # --------------------------------------------------
    # AGREEMENT VS DISAGREEMENT
    # --------------------------------------------------

    st.markdown("#### Agreement and Disagreement Distribution")

    agreement_distribution = pd.DataFrame({
        "Comparison": [
            "Agreement",
            "Disagreement"
        ],
        "Reviews": [
            agreement_count,
            disagreement_count
        ]
    })

    chart_col, table_col = st.columns([2, 1])

    with chart_col:

        st.bar_chart(
            agreement_distribution.set_index("Comparison"),
            use_container_width=True
        )

    with table_col:

        st.dataframe(
            agreement_distribution,
            use_container_width=True,
            hide_index=True
        )

    st.divider()


    # --------------------------------------------------
    # DISAGREEMENT EXPLORATION
    # --------------------------------------------------

    st.markdown("#### Reviews with Conflicting Sentiment")

    st.write(
        """
        Examine reviews where the sentiment inferred from
        the star rating differs from the sentiment detected
        in the written feedback.
        """
    )

    disagreement_data = comparison_data[
        ~comparison_data["sentiment_agreement"]
    ].copy()

    if disagreement_data.empty:

        st.success(
            "No sentiment disagreements were found "
            "among the available paired reviews."
        )

    else:

        disagreement_data = disagreement_data.rename(
            columns={
                "sentiment_rating": "Rating Sentiment",
                "sentiment_text": "Text Sentiment",
                "review_text": "Customer Review",
                "app_name": "Banking Application",
                "rating": "Star Rating",
            }
        )

        st.dataframe(
            disagreement_data[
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
            height=400
        )

        st.caption(
            "These reviews provide opportunities for further "
            "investigation into differences between customer "
            "ratings and written feedback."
        )

st.divider()


# ==================================================
# 12. SENTIMENT TRENDS OVER TIME
# ==================================================

st.header("5. Sentiment Trends Over Time")

st.write(
    """
    This section examines how customer sentiment and review
    activity change over time.

    Monthly aggregation helps identify periods of increasing
    or decreasing positive and negative feedback, while
    review volume provides context for interpreting those
    changes.
    """
)

trend_data = reviews.dropna(
    subset=["review_date"]
).copy()


if trend_data.empty:

    st.info(
        "No valid review dates are available for trend analysis."
    )

else:

    # --------------------------------------------------
    # MONTHLY REVIEW VOLUME
    # --------------------------------------------------

    st.markdown("#### Monthly Review Volume")

    st.write(
        "Shows the number of customer reviews received each month."
    )

    monthly_volume = (
        trend_data
        .set_index("review_date")
        .resample("MS")
        .size()
        .rename("Review Volume")
    )

    st.line_chart(
        monthly_volume,
        use_container_width=True
    )

    st.divider()


    # --------------------------------------------------
    # MONTHLY TEXT-BASED SENTIMENT
    # --------------------------------------------------

    st.markdown("#### Monthly Text-Based Sentiment")

    st.write(
        """
        Tracks the monthly percentage of positive, neutral
        and negative sentiment detected from written reviews.
        """
    )

    text_trend_data = trend_data.dropna(
        subset=["sentiment_text"]
    ).copy()

    monthly_text_counts = pd.DataFrame()

    if text_trend_data.empty:

        st.info(
            "No text-based sentiment data is available "
            "for monthly trend analysis."
        )

    else:

        monthly_text_counts = (
            text_trend_data
            .groupby([
                pd.Grouper(key="review_date", freq="MS"),
                "sentiment_text"
            ])
            .size()
            .unstack(fill_value=0)
            .reindex(columns=VALID_SENTIMENTS, fill_value=0)
            .sort_index()
        )

        monthly_text_percentages = (
            monthly_text_counts
            .div(monthly_text_counts.sum(axis=1), axis=0)
            .mul(100)
        )

        st.line_chart(
            monthly_text_percentages,
            use_container_width=True
        )

        st.caption(
            "Monthly percentages use the available text-based "
            "sentiment labels within each month."
        )

    st.divider()


    # --------------------------------------------------
    # MONTHLY RATING-BASED SENTIMENT
    # --------------------------------------------------

    st.markdown("#### Monthly Rating-Based Sentiment")

    st.write(
        """
        Tracks the monthly percentage of positive, neutral
        and negative sentiment derived from customer ratings.
        """
    )

    rating_trend_data = trend_data.dropna(
        subset=["sentiment_rating"]
    ).copy()

    monthly_rating_counts = pd.DataFrame()

    if rating_trend_data.empty:

        st.info(
            "No rating-based sentiment data is available "
            "for monthly trend analysis."
        )

    else:

        monthly_rating_counts = (
            rating_trend_data
            .groupby([
                pd.Grouper(key="review_date", freq="MS"),
                "sentiment_rating"
            ])
            .size()
            .unstack(fill_value=0)
            .reindex(columns=VALID_SENTIMENTS, fill_value=0)
            .sort_index()
        )

        monthly_rating_percentages = (
            monthly_rating_counts
            .div(monthly_rating_counts.sum(axis=1), axis=0)
            .mul(100)
        )

        st.line_chart(
            monthly_rating_percentages,
            use_container_width=True
        )

        st.caption(
            "Monthly percentages use the available rating-based "
            "sentiment labels within each month."
        )


    # --------------------------------------------------
    # MONTHLY SENTIMENT SUMMARY
    # --------------------------------------------------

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
                    how="outer"
                )
                if not monthly_summary.empty
                else rating_summary
            )

        monthly_summary = (
            monthly_summary.join(
                monthly_volume,
                how="outer"
            )
            if not monthly_summary.empty
            else monthly_volume.to_frame()
        )

        monthly_summary.index.name = "Review Month"

        st.dataframe(
            monthly_summary.fillna(0).astype(int),
            use_container_width=True
        )


st.divider()


# ==================================================
# 13. SENTIMENT DATA QUALITY
# ==================================================

st.header("6. Sentiment Data Quality")

st.write(
    """
    This section provides a summary of data completeness
    across the sentiment fields used in this dashboard.

    It helps identify missing sentiment labels, scores
    and review dates that may affect the available analysis.
    """
)

with st.expander("View Sentiment Data Quality"):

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

    st.dataframe(
        quality_data,
        use_container_width=True,
        hide_index=True
    )


# ==================================================
# 14. FOOTER
# ==================================================

st.divider()

st.caption(
    "Sauti Insights | Customer Sentiment Analysis"
)




"""
Sauti Insights - Review Explorer
Historical customer review exploration and filtering.
"""

from pathlib import Path
import sys

import pandas as pd
import streamlit as st

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.deployment.data import load_deployment_data
from app.utils.ui import apply_app_style, render_sidebar


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Review Explorer | Sauti Insights",
    page_icon="🔎",
    layout="wide"
)

apply_app_style()
render_sidebar()


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("🔎 Review Explorer")

st.write(
    "Explore, search and investigate historical customer "
    "reviews from Equity Mobile, KCB Mobile and MCo-opCash Retail."
)


# --------------------------------------------------
# EXPECTED DATA STRUCTURE
# --------------------------------------------------

EXPECTED_COLUMNS = [
    "review_id",
    "app_name",
    "review_text",
    "rating",
    "review_date",
    "category",
    "category_source",
    "confidence",
    "sentiment_rating",
    "sentiment_text",
    "sentiment_score",
]


# --------------------------------------------------
# LOAD DEPLOYMENT DATA
# --------------------------------------------------

@st.cache_data(show_spinner="Loading historical reviews...")
def get_reviews():
    return load_deployment_data()


try:
    reviews = get_reviews()

except Exception as exc:
    st.error("Unable to load deployment data.")
    st.exception(exc)
    st.stop()


# --------------------------------------------------
# VERIFY DATA STRUCTURE
# --------------------------------------------------

missing_columns = [
    column for column in EXPECTED_COLUMNS
    if column not in reviews.columns
]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()


# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

reviews = reviews.copy()

reviews["review_date"] = pd.to_datetime(
    reviews["review_date"],
    errors="coerce"
)

reviews["rating"] = pd.to_numeric(
    reviews["rating"],
    errors="coerce"
)

reviews["review_text"] = (
    reviews["review_text"].fillna("").astype(str)
)

reviews["app_name"] = (
    reviews["app_name"].fillna("Unknown")
)

reviews["category"] = (
    reviews["category"].fillna("Unlabelled")
)

reviews["category_source"] = (
    reviews["category_source"].fillna("unlabelled")
)

reviews = (
    reviews.dropna(subset=["review_date"])
    .reset_index(drop=True)
)


# --------------------------------------------------
# REVIEW FILTERS
# --------------------------------------------------

st.subheader("Review Filters")

with st.container(border=True):

    filter_col1, filter_col2 = st.columns(2)

    # Banking application filter
    with filter_col1:

        app_options = sorted(
            reviews["app_name"].unique().tolist()
        )

        selected_apps = st.multiselect(
            "Banking Application",
            options=app_options,
            default=app_options,
            placeholder="Select applications"
        )

    # Rating filter
    with filter_col2:

        rating_options = sorted(
            reviews["rating"].dropna().unique().tolist()
        )

        selected_ratings = st.multiselect(
            "Customer Rating",
            options=rating_options,
            default=rating_options,
            placeholder="Select ratings",
            format_func=lambda rating: f"{rating:g} ⭐"
        )

    filter_col3, filter_col4 = st.columns(2)

    # Date filter
    with filter_col3:

        min_date = reviews["review_date"].min().date()
        max_date = reviews["review_date"].max().date()

        selected_dates = st.date_input(
            "Review Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            format="YYYY-MM-DD"
        )

    # Keyword filter
    with filter_col4:

        keyword = st.text_input(
            "Search Review Text",
            placeholder="Search for words or phrases..."
        )


# --------------------------------------------------
# APPLY FILTERS
# --------------------------------------------------

filtered_reviews = reviews.copy()

# Application filter
if selected_apps:
    filtered_reviews = filtered_reviews[
        filtered_reviews["app_name"].isin(selected_apps)
    ]
else:
    filtered_reviews = filtered_reviews.iloc[0:0]


# Rating filter
if selected_ratings:
    filtered_reviews = filtered_reviews[
        filtered_reviews["rating"].isin(selected_ratings)
    ]
else:
    filtered_reviews = filtered_reviews.iloc[0:0]


# Date filter
if isinstance(selected_dates, (tuple, list)):

    if len(selected_dates) == 2:

        start_date, end_date = selected_dates

    elif len(selected_dates) == 1:

        start_date = end_date = selected_dates[0]

    else:
        start_date = end_date = None

elif selected_dates:
    start_date = end_date = selected_dates

else:
    start_date = end_date = None


if start_date is not None and end_date is not None:

    filtered_reviews = filtered_reviews[
        filtered_reviews["review_date"].dt.date.between(
            start_date,
            end_date
        )
    ]


# Keyword filter
if keyword.strip():

    filtered_reviews = filtered_reviews[
        filtered_reviews["review_text"].str.contains(
            keyword.strip(),
            case=False,
            na=False,
            regex=False
        )
    ]


# --------------------------------------------------
# FILTER RESULTS SUMMARY
# --------------------------------------------------

st.caption(
    f"Showing **{len(filtered_reviews):,}** of "
    f"**{len(reviews):,}** historical reviews"
)

st.divider()


# --------------------------------------------------
# FILTERED REVIEW STATISTICS
# --------------------------------------------------

st.subheader("Review Overview")

total_filtered = len(filtered_reviews)

average_rating = (
    filtered_reviews["rating"].mean()
    if total_filtered > 0
    else 0
)

applications_count = (
    filtered_reviews["app_name"].nunique()
    if total_filtered > 0
    else 0
)

metric1, metric2, metric3 = st.columns(3)

metric1.metric(
    "Reviews Found",
    f"{total_filtered:,}"
)

metric2.metric(
    "Average Customer Rating",
    f"{average_rating:.2f} / 5"
    if total_filtered > 0 and pd.notna(average_rating)
    else "N/A"
)

metric3.metric(
    "Applications",
    applications_count
)

st.divider()


# --------------------------------------------------
# FILTERED CUSTOMER REVIEWS
# --------------------------------------------------

st.subheader("Customer Reviews")

if filtered_reviews.empty:

    st.warning(
        "No reviews match your selected filters. "
        "Try adjusting your search criteria."
    )

else:

    display_columns = [
        "app_name",
        "review_text",
        "rating",
        "review_date",
        "category",
        "category_source",
        "confidence",
        "sentiment_rating",
        "sentiment_text",
    ]

    display_reviews = (
        filtered_reviews[display_columns]
        .sort_values("review_date", ascending=False)
    )

    st.dataframe(
        display_reviews,
        use_container_width=True,
        hide_index=True,
        height=550,
        column_config={
            "app_name": st.column_config.TextColumn(
                "Banking Application",
                width="medium"
            ),
            "review_text": st.column_config.TextColumn(
                "Customer Review",
                width="large"
            ),
            "rating": st.column_config.NumberColumn(
                "Rating",
                format="%.0f ⭐"
            ),
            "review_date": st.column_config.DateColumn(
                "Review Date",
                format="YYYY-MM-DD"
            ),
            "category": st.column_config.TextColumn(
                "Issue Category",
                width="medium"
            ),
            "category_source": st.column_config.TextColumn(
                "Category Source",
                width="medium"
            ),
            "confidence": st.column_config.NumberColumn(
                "Prediction Confidence",
                format="%.2f"
            ),
            "sentiment_rating": st.column_config.TextColumn(
                "Rating Sentiment"
            ),
            "sentiment_text": st.column_config.TextColumn(
                "Text Sentiment"
            ),
        }
    )

    st.caption(
        "Category source distinguishes human-annotated labels "
        "from model-generated predictions."
    )


# --------------------------------------------------
# CSV EXPORT
# --------------------------------------------------

st.divider()

st.subheader("Export Reviews")

csv_data = filtered_reviews[EXPECTED_COLUMNS].to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Reviews",
    data=csv_data,
    file_name="sauti_insights_filtered_reviews.csv",
    mime="text/csv",
    disabled=filtered_reviews.empty
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Sauti Insights | Historical Customer Review Explorer"
)

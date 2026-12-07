
"""
Sauti Insights - Review Explorer

Explore, search, filter and export customer
reviews across digital banking applications.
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
    page_title="Sauti Insights | Review Explorer",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
# 3. GLOBAL STYLING AND NAVIGATION
# ==================================================

apply_app_style()
render_sidebar()
render_dataset_selector()


# ==================================================
# 4. PAGE-SPECIFIC STYLING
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
        padding: 23px 27px;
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
        font-size: 27px;
        font-weight: 750;
        margin: 0 0 7px 0;
    }

    .page-description {
        color: #DCEAF5;
        font-size: 14px;
        line-height: 1.6;
        margin: 0;
    }

    .section-heading {
        color: #0B2F59;
        font-size: 19px;
        font-weight: 700;
        margin-bottom: 3px;
    }

    .section-description {
        color: #718096;
        font-size: 12px;
        margin-bottom: 14px;
    }

    .results-count {
        background: #EAF8F4;
        color: #087D68;
        padding: 6px 11px;
        border-radius: 7px;
        font-size: 12px;
        font-weight: 700;
        display: inline-block;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# Re-apply shared theme styles after page-specific CSS so active theme wins.
apply_app_style()  # Re-apply theme after local page styles



# ==================================================
# 5. PAGE HEADER
# ==================================================

st.html(
    """
    <div class="page-header">

        <div class="page-eyebrow">
            CUSTOMER FEEDBACK ANALYTICS
        </div>

        <h1 class="page-title">
            Review Explorer
        </h1>

        <p class="page-description">
            Search, filter and investigate customer feedback
            across Kenya's digital banking applications.
        </p>

    </div>
    """
)


# ==================================================
# 6. EXPECTED DATA STRUCTURE
# ==================================================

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


# ==================================================
# 7. LOAD ACTIVE DATASET
# ==================================================

try:

    reviews = get_active_dataset()

except Exception:

    st.error(
        "Unable to load the selected review dataset. "
        "Please check the dataset configuration."
    )

    with st.expander("Technical error details"):
        st.exception(sys.exc_info()[1])

    st.stop()


# ==================================================
# 8. VALIDATE DATA STRUCTURE
# ==================================================

missing_columns = [
    column
    for column in EXPECTED_COLUMNS
    if column not in reviews.columns
]

if missing_columns:

    st.error(
        f"Missing required data columns: {missing_columns}"
    )

    st.stop()


if reviews.empty:

    st.warning(
        "No customer reviews are currently available "
        "in the selected dataset."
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

reviews["review_text"] = (
    reviews["review_text"]
    .fillna("")
    .astype(str)
)

reviews["app_name"] = (
    reviews["app_name"]
    .fillna("Unknown")
)

reviews["category"] = (
    reviews["category"]
    .fillna("Unlabelled")
)

reviews["category_source"] = (
    reviews["category_source"]
    .fillna("unlabelled")
)

reviews = (
    reviews
    .dropna(subset=["review_date"])
    .reset_index(drop=True)
)

if reviews.empty:

    st.warning(
        "No reviews with valid review dates are available "
        "in the selected dataset."
    )

    st.stop()


# ==================================================
# 10. REVIEW FILTERS
# ==================================================

st.markdown(
    '<div class="section-heading">Filter Customer Reviews</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Narrow down the reviews in your selected dataset
        using the available filters.
    </div>
    """,
    unsafe_allow_html=True,
)


with st.container(border=True):

    # ----------------------------------------------
    # APPLICATION AND RATING FILTERS
    # ----------------------------------------------

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:

        app_options = sorted(
            reviews["app_name"].unique().tolist()
        )

        selected_apps = st.multiselect(
            "Banking Application",
            options=app_options,
            default=app_options,
            placeholder="Select applications",
        )

    with filter_col2:

        rating_options = sorted(
            reviews["rating"].dropna().unique().tolist()
        )

        selected_ratings = st.multiselect(
            "Customer Rating",
            options=rating_options,
            default=rating_options,
            placeholder="Select ratings",
            format_func=lambda rating: f"{rating:g} stars",
        )

    # ----------------------------------------------
    # DATE AND KEYWORD FILTERS
    # ----------------------------------------------

    filter_col3, filter_col4 = st.columns(2)

    with filter_col3:

        min_date = reviews["review_date"].min().date()
        max_date = reviews["review_date"].max().date()

        selected_dates = st.date_input(
            "Review Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            format="YYYY-MM-DD",
        )

    with filter_col4:

        keyword = st.text_input(
            "Search Review Text",
            placeholder="Search for words or phrases...",
        )


# ==================================================
# 11. APPLY FILTERS
# ==================================================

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
            end_date,
        )
    ]


# Keyword filter
if keyword.strip():

    filtered_reviews = filtered_reviews[
        filtered_reviews["review_text"].str.contains(
            keyword.strip(),
            case=False,
            na=False,
            regex=False,
        )
    ]


# ==================================================
# 12. FILTERED REVIEW STATISTICS
# ==================================================

total_filtered = len(filtered_reviews)

average_rating = (
    filtered_reviews["rating"].mean()
    if total_filtered > 0
    else None
)

applications_count = (
    filtered_reviews["app_name"].nunique()
    if total_filtered > 0
    else 0
)


# ==================================================
# 13. REVIEW KPI CARDS
# ==================================================

st.markdown(
    '<div class="section-heading">Review Overview</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        A summary of customer feedback matching your selected filters.
    </div>
    """,
    unsafe_allow_html=True,
)

metric_cols = st.columns(3, gap="medium")

render_metric_card(
    metric_cols[0],
    "Reviews Found",
    f"{total_filtered:,}",
    f"Out of {len(reviews):,} reviews in the selected dataset",
)

render_metric_card(
    metric_cols[1],
    "Average Customer Rating",
    (
        f"{average_rating:.2f} / 5"
        if average_rating is not None and pd.notna(average_rating)
        else "N/A"
    ),
    "Average rating of matching reviews",
)

render_metric_card(
    metric_cols[2],
    "Applications",
    str(applications_count),
    "Applications represented in results",
)


# ==================================================
# 14. REVIEW RESULTS AND EXPORT
# ==================================================

st.markdown(
    '<div class="section-heading">Customer Review Results</div>',
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="section-description">
        Inspect the matching reviews or export them for further analysis.
    </div>
    """,
    unsafe_allow_html=True,
)


results_tab, export_tab = st.tabs(
    [
        "Review Results",
        "Export Reviews",
    ]
)


# ==================================================
# TAB 1: REVIEW RESULTS
# ==================================================

with results_tab:

    st.markdown(
        f"""
        <div style="margin-bottom: 12px;">
            <span class="results-count">
                {total_filtered:,} reviews found
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if filtered_reviews.empty:

        st.info(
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
                    width="medium",
                ),

                "review_text": st.column_config.TextColumn(
                    "Customer Review",
                    width="large",
                ),

                "rating": st.column_config.NumberColumn(
                    "Rating",
                    format="%.0f",
                ),

                "review_date": st.column_config.DateColumn(
                    "Review Date",
                    format="YYYY-MM-DD",
                ),

                "category": st.column_config.TextColumn(
                    "Issue Category",
                    width="medium",
                ),

                "category_source": st.column_config.TextColumn(
                    "Category Source",
                    width="medium",
                ),

                "confidence": st.column_config.NumberColumn(
                    "Prediction Confidence",
                    format="%.2f",
                ),

                "sentiment_rating": st.column_config.TextColumn(
                    "Rating Sentiment",
                ),

                "sentiment_text": st.column_config.TextColumn(
                    "Text Sentiment",
                ),
            },
        )

        st.caption(
            "Category source distinguishes human-annotated "
            "labels from model-generated predictions."
        )


# ==================================================
# TAB 2: EXPORT REVIEWS
# ==================================================

with export_tab:

    st.markdown("#### Download Filtered Reviews")

    st.write(
        """
        Export the reviews matching your current filters
        as a CSV file for further analysis.
        """
    )

    st.metric(
        "Reviews Available for Export",
        f"{total_filtered:,}",
    )

    csv_data = filtered_reviews[
        EXPECTED_COLUMNS
    ].to_csv(
        index=False,
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Reviews",
        data=csv_data,
        file_name="sauti_insights_filtered_reviews.csv",
        mime="text/csv",
        disabled=filtered_reviews.empty,
        use_container_width=True,
    )

    st.caption(
        "The export contains the original expected review columns "
        "and respects all currently applied filters."
    )


# ==================================================
# 15. FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "Sauti Insights · Customer Review Explorer"
)


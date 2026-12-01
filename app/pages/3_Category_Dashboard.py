
"""
Sauti Insights - Category Dashboard

Purpose:
Analyse customer issue categories across banking applications,
identify frequently reported experiences and monitor category trends.

Dashboard sections:
1. Category Overview
2. Category Distribution
3. Category Breakdown by Application
4. Category Trends Over Time
5. Data Quality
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


from src.deployment.data import load_deployment_data
from src.deployment.schema import CATEGORIES
from app.utils.ui import apply_app_style, render_sidebar


# ============================================================
# 2. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Category Dashboard | Sauti Insights",
    page_icon="🏷️",
    layout="wide"
)

apply_app_style()
render_sidebar()


# ============================================================
# 3. DATA LOADING AND PREPARATION
# ============================================================

@st.cache_data(show_spinner="Loading category data...")
def get_historical_category_data():
    """
    Load the existing historical deployment dataset.
    """

    return load_deployment_data()


def get_active_category_data():
    """
    Return the active dataset.

    Historical data is used by default.

    Future integration:
    The shared dataset manager can place a prepared DataFrame
    in st.session_state['active_dataset'].

    The active DataFrame must contain the expected deployment
    columns, including category and category_source.
    """

    active_data = st.session_state.get("active_dataset")

    if isinstance(active_data, pd.DataFrame):
        return active_data.copy()

    return get_historical_category_data().copy()


EXPECTED_COLUMNS = [
    "review_id",
    "app_name",
    "review_text",
    "rating",
    "review_date",
    "category",
    "category_source",
    "confidence"
]


def prepare_category_data(data):
    """
    Validate and prepare the dataset for category analysis.
    """

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data = data.copy()

    data["review_date"] = pd.to_datetime(
        data["review_date"],
        errors="coerce"
    )

    data["rating"] = pd.to_numeric(
        data["rating"],
        errors="coerce"
    )

    data["confidence"] = pd.to_numeric(
        data["confidence"],
        errors="coerce"
    )

    data["app_name"] = (
        data["app_name"]
        .fillna("Unknown")
        .astype(str)
        .str.strip()
    )

    data["review_text"] = (
        data["review_text"]
        .fillna("")
        .astype(str)
    )

    data["category"] = (
        data["category"]
        .astype("string")
        .str.strip()
    )

    data["category_source"] = (
        data["category_source"]
        .astype("string")
        .str.strip()
    )

    return data


try:
    reviews = get_active_category_data()
    reviews = prepare_category_data(reviews)

except Exception as exc:
    st.error("Unable to load or prepare category data.")
    st.exception(exc)
    st.stop()


# ============================================================
# 4. PAGE HEADER
# ============================================================

st.title("🏷️ Category Dashboard")

st.write(
    """
    Explore the types of issues and experiences reported by
    customers using banking applications.

    This dashboard analyses customer feedback categories,
    compares experiences across applications and tracks
    how reported issues change over time.
    """
)

st.caption(
    "Category assignments may originate from human annotations "
    "or machine learning predictions. Their sources are retained "
    "throughout the analysis."
)

st.divider()


# ============================================================
# 5. SHARED FILTERS
# ============================================================

st.header("Filter Your Analysis")

st.write(
    "Use the filters below to explore specific applications, "
    "periods and category assignment sources. All dashboard "
    "sections will update using the selected filters."
)

filter_col1, filter_col2, filter_col3 = st.columns(3)

# Application filter
available_apps = sorted(
    reviews["app_name"].dropna().unique().tolist()
)

with filter_col1:
    selected_apps = st.multiselect(
        "Banking Application",
        options=available_apps,
        default=available_apps,
        help="Select one or more banking applications."
    )

# Category source filter
available_sources = [
    source
    for source in [
        "human_annotated",
        "model_prediction",
        "unlabelled"
    ]
    if source in reviews["category_source"].dropna().unique()
]

source_labels = {
    "human_annotated": "Human Annotated",
    "model_prediction": "Model Predicted",
    "unlabelled": "Unlabelled"
}

with filter_col2:
    selected_sources = st.multiselect(
        "Category Assignment Source",
        options=available_sources,
        default=available_sources,
        format_func=lambda source: source_labels.get(
            source, source
        ),
        help="Choose which category assignment sources to include."
    )

# Date filter
valid_dates = reviews["review_date"].dropna()

with filter_col3:

    if not valid_dates.empty:

        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        selected_dates = st.date_input(
            "Review Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
            help="Choose the period to include in the analysis."
        )

    else:
        selected_dates = (None, None)
        st.info("No valid review dates available.")

# Apply filters
filtered_reviews = reviews.copy()

filtered_reviews = filtered_reviews[
    filtered_reviews["app_name"].isin(selected_apps)
]

filtered_reviews = filtered_reviews[
    filtered_reviews["category_source"].isin(selected_sources)
]

if (
    isinstance(selected_dates, (tuple, list))
    and len(selected_dates) == 2
    and selected_dates[0] is not None
    and selected_dates[1] is not None
):

    start_date, end_date = selected_dates

    filtered_reviews = filtered_reviews[
        filtered_reviews["review_date"].dt.date.between(
            start_date,
            end_date
        )
    ]

elif not valid_dates.empty:
    filtered_reviews = filtered_reviews[
        filtered_reviews["review_date"].notna()
    ]

# Only approved categories are included in category analysis
classified_reviews = filtered_reviews[
    filtered_reviews["category"].isin(CATEGORIES)
].copy()

st.caption(
    f"Showing {len(filtered_reviews):,} reviews, "
    f"including {len(classified_reviews):,} classified reviews."
)

st.divider()


# ============================================================
# 6. CATEGORY OVERVIEW
# ============================================================

st.header("1. Category Overview")

st.write(
    """
    Get a quick overview of customer feedback categories,
    including the number of classified reviews and how
    category assignments are distributed between human
    annotations and model predictions.
    """
)

total_reviews = len(filtered_reviews)
total_classified = len(classified_reviews)

human_count = (
    classified_reviews["category_source"]
    == "human_annotated"
).sum()

model_count = (
    classified_reviews["category_source"]
    == "model_prediction"
).sum()

unique_categories = classified_reviews["category"].nunique()

metric1, metric2, metric3, metric4 = st.columns(4)

metric1.metric(
    "Total Reviews",
    f"{total_reviews:,}"
)

metric2.metric(
    "Classified Reviews",
    f"{total_classified:,}"
)

metric3.metric(
    "Unique Categories",
    f"{unique_categories:,}"
)

metric4.metric(
    "Unclassified Reviews",
    f"{total_reviews - total_classified:,}"
)

st.subheader("Category Assignment Sources")

source_summary = pd.DataFrame({
    "Assignment Source": [
        "Human Annotated",
        "Model Predicted"
    ],
    "Review Count": [
        human_count,
        model_count
    ]
})

if total_classified > 0:

    source_summary["Percentage (%)"] = (
        source_summary["Review Count"]
        / total_classified * 100
    )

else:
    source_summary["Percentage (%)"] = 0.0

source_col1, source_col2 = st.columns(2)

with source_col1:

    st.write("**Review Assignment Distribution**")

    st.bar_chart(
        source_summary.set_index("Assignment Source")[
            "Review Count"
        ]
    )

with source_col2:

    st.write("**Assignment Source Summary**")

    st.dataframe(
        source_summary.style.format({
            "Review Count": "{:,.0f}",
            "Percentage (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

st.caption(
    "Human annotations take priority over model predictions "
    "in the final deployment dataset. Percentages use classified "
    "reviews as their denominator."
)


# ============================================================
# 7. CATEGORY DISTRIBUTION
# ============================================================

st.divider()

st.header("2. Category Distribution")

st.write(
    """
    Examine how customer reviews are distributed across
    the seven approved categories. This helps identify
    the most and least frequently reported experiences.
    """
)

if not classified_reviews.empty:

    category_counts = (
        classified_reviews["category"]
        .value_counts()
        .reindex(CATEGORIES, fill_value=0)
    )

    category_distribution = pd.DataFrame({
        "Category": category_counts.index,
        "Review Count": category_counts.values
    })

    category_distribution["Percentage (%)"] = (
        category_distribution["Review Count"]
        / total_classified * 100
    )

    category_distribution = (
        category_distribution
        .sort_values("Review Count", ascending=False)
        .reset_index(drop=True)
    )

    st.subheader("Reviews Across Categories")

    st.bar_chart(
        category_distribution.set_index("Category")[
            "Review Count"
        ]
    )

    st.subheader("Category Distribution Summary")

    st.dataframe(
        category_distribution.style.format({
            "Review Count": "{:,.0f}",
            "Percentage (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    # Most and least reported categories
    highest = category_distribution.iloc[0]
    lowest = category_distribution.iloc[-1]

    observation_col1, observation_col2 = st.columns(2)

    with observation_col1:
        st.metric(
            "Most Reported Category",
            highest["Category"],
            f'{highest["Percentage (%)"]:.2f}% of classified reviews'
        )

    with observation_col2:
        st.metric(
            "Least Reported Category",
            lowest["Category"],
            f'{lowest["Percentage (%)"]:.2f}% of classified reviews'
        )

else:
    st.info(
        "No classified reviews are available for the selected filters."
    )

st.caption(
    "Category percentages use classified reviews as the denominator. "
    "Review frequency does not necessarily represent the prevalence "
    "of issues among all banking customers."
)


# ============================================================
# 8. CATEGORY BREAKDOWN BY APPLICATION
# ============================================================

st.divider()

st.header("3. Category Breakdown by Application")

st.write(
    """
    Compare customer feedback categories across banking
    applications. This helps identify which types of
    experiences are most frequently represented in each app.
    """
)

if not classified_reviews.empty:

    app_category_counts = pd.crosstab(
        classified_reviews["app_name"],
        classified_reviews["category"]
    )

    app_category_counts = app_category_counts.reindex(
        columns=CATEGORIES,
        fill_value=0
    )

    app_category_percentages = (
        app_category_counts
        .div(
            app_category_counts.sum(axis=1).replace(0, pd.NA),
            axis=0
        )
        .mul(100)
        .fillna(0)
    )

    st.subheader("Review Counts by Application")

    st.write(
        "Compare the absolute number of reviews assigned "
        "to each category across the selected applications."
    )

    st.bar_chart(app_category_counts)

    st.subheader("Category Distribution Within Each Application")

    st.write(
        "Percentages are calculated separately for each application, "
        "allowing comparisons even when review volumes differ."
    )

    st.bar_chart(app_category_percentages)

    # Detailed summary
    app_summary_rows = []

    for app_name in app_category_counts.index:

        for category in CATEGORIES:

            app_summary_rows.append({
                "Application": app_name,
                "Category": category,
                "Review Count": app_category_counts.loc[
                    app_name, category
                ],
                "Percentage (%)": app_category_percentages.loc[
                    app_name, category
                ]
            })

    app_summary = pd.DataFrame(app_summary_rows)

    st.subheader("Application Category Summary")

    st.dataframe(
        app_summary.style.format({
            "Review Count": "{:,.0f}",
            "Percentage (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    # Most frequent category per application
    st.subheader("Most Reported Category per Application")

    most_reported_rows = []

    for app_name in app_category_counts.index:

        counts = app_category_counts.loc[app_name]

        if counts.sum() == 0:
            continue

        most_common = counts.idxmax()

        most_reported_rows.append({
            "Application": app_name,
            "Most Reported Category": most_common,
            "Review Count": counts.max(),
            "Percentage (%)": app_category_percentages.loc[
                app_name, most_common
            ]
        })

    most_reported_df = pd.DataFrame(most_reported_rows)

    if not most_reported_df.empty:

        st.dataframe(
            most_reported_df.style.format({
                "Review Count": "{:,.0f}",
                "Percentage (%)": "{:.2f}%"
            }),
            use_container_width=True,
            hide_index=True
        )

else:
    st.info(
        "No classified application reviews are available "
        "for the selected filters."
    )

st.caption(
    "Application percentages use each application's classified "
    "reviews as the denominator."
)


# ============================================================
# 9. CATEGORY TRENDS OVER TIME
# ============================================================

st.divider()

st.header("4. Category Trends Over Time")

st.write(
    """
    Monitor how customer feedback categories change over time.
    Monthly trends help identify recurring issues, emerging
    concerns and changes in the relative distribution of feedback.
    """
)

trend_df = classified_reviews.dropna(
    subset=["review_date"]
).copy()

if not trend_df.empty:

    trend_df["Review Month"] = (
        trend_df["review_date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_counts = pd.crosstab(
        trend_df["Review Month"],
        trend_df["category"]
    )

    monthly_counts = monthly_counts.reindex(
        columns=CATEGORIES,
        fill_value=0
    ).sort_index()

    st.subheader("Monthly Review Volume by Category")

    st.write(
        "This chart shows how the number of reviews assigned "
        "to each category changes across months."
    )

    st.line_chart(monthly_counts)

    # Monthly percentages
    monthly_totals = monthly_counts.sum(axis=1)

    monthly_percentages = (
        monthly_counts
        .div(monthly_totals.replace(0, pd.NA), axis=0)
        .mul(100)
        .fillna(0)
    )

    st.subheader("Monthly Category Distribution (%)")

    st.write(
        "This chart compares category percentages within each "
        "month, accounting for differences in monthly review volume."
    )

    st.line_chart(monthly_percentages)

    # Monthly summary
    st.subheader("Monthly Category Summary")

    monthly_summary = (
        monthly_counts
        .reset_index()
        .melt(
            id_vars="Review Month",
            var_name="Category",
            value_name="Review Count"
        )
    )

    monthly_summary["Percentage (%)"] = (
        monthly_summary.apply(
            lambda row: (
                row["Review Count"]
                / monthly_totals.loc[row["Review Month"]] * 100
                if monthly_totals.loc[row["Review Month"]] > 0
                else 0
            ),
            axis=1
        )
    )

    st.dataframe(
        monthly_summary.style.format({
            "Review Count": "{:,.0f}",
            "Percentage (%)": "{:.2f}%"
        }),
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Months Covered",
        f"{len(monthly_counts):,}"
    )

else:

    st.info(
        "No classified reviews with valid dates are available "
        "for monthly trend analysis."
    )

st.caption(
    "Monthly percentages use classified reviews with valid dates "
    "in each month as the denominator. These trends describe "
    "observed review patterns and do not establish their causes."
)


# ============================================================
# 10. DATA QUALITY
# ============================================================

st.divider()

st.header("5. Data Quality")

st.write(
    """
    Review the completeness of the data used in this dashboard.
    This section highlights missing values in important fields
    and helps assess the reliability of the available analysis.
    """
)

quality_fields = [
    "review_text",
    "app_name",
    "review_date",
    "category",
    "category_source",
    "confidence"
]

quality_rows = []

for field in quality_fields:

    available = filtered_reviews[field].notna().sum()

    missing = filtered_reviews[field].isna().sum()

    quality_rows.append({
        "Data Field": field.replace("_", " ").title(),
        "Available Records": available,
        "Missing Records": missing,
        "Completeness (%)": (
            available / len(filtered_reviews) * 100
            if len(filtered_reviews) > 0
            else 0
        )
    })

quality_summary = pd.DataFrame(quality_rows)

quality_col1, quality_col2 = st.columns(2)

with quality_col1:

    st.metric(
        "Records in Selected Dataset",
        f"{len(filtered_reviews):,}"
    )

with quality_col2:

    st.metric(
        "Classified Records",
        f"{len(classified_reviews):,}"
    )

st.subheader("Data Completeness")

st.dataframe(
    quality_summary.style.format({
        "Available Records": "{:,.0f}",
        "Missing Records": "{:,.0f}",
        "Completeness (%)": "{:.2f}%"
    }),
    use_container_width=True,
    hide_index=True
)

# Validate category values
invalid_categories = (
    filtered_reviews["category"].notna()
    & ~filtered_reviews["category"].isin(CATEGORIES)
).sum()

invalid_sources = (
    filtered_reviews["category_source"].notna()
    & ~filtered_reviews["category_source"].isin([
        "human_annotated",
        "model_prediction",
        "unlabelled"
    ])
).sum()

st.subheader("Category Validation")

validation_col1, validation_col2 = st.columns(2)

validation_col1.metric(
    "Unrecognized Categories",
    f"{invalid_categories:,}"
)

validation_col2.metric(
    "Unrecognized Assignment Sources",
    f"{invalid_sources:,}"
)

if invalid_categories == 0 and invalid_sources == 0:
    st.success(
        "All available category assignments and sources "
        "follow the approved classification scheme."
    )
else:
    st.warning(
        "Some records contain category labels or assignment "
        "sources outside the approved classification scheme."
    )

st.caption(
    "Prediction confidence is only expected for model-predicted "
    "records. Human-annotated records do not require model confidence."
)


# ============================================================
# 11. FOOTER
# ============================================================

st.divider()

st.caption(
    "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
)




"""
Sauti Insights - Category Dashboard

Explore customer issue categories, classification coverage,
application differences and category trends.
"""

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

from src.deployment.dataset_manager import (
    get_active_dataset,
    render_dataset_selector,
)

from src.deployment.schema import CATEGORIES

from app.utils.ui import (
    apply_app_style,
    render_sidebar,
    render_metric_card,
)

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"


# ==================================================
# 2. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sauti Insights | Category Dashboard",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_app_style()
render_sidebar()
render_dataset_selector()

# ============================================================
# 3. PAGE STYLING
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
# 3. DATA LOADING
# ============================================================




EXPECTED_COLUMNS = [
    "review_id",
    "app_name",
    "review_text",
    "rating",
    "review_date",
    "category",
    "category_source",
    "confidence",
]


def prepare_category_data(data):
    """Validate and prepare data for category analysis."""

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
        errors="coerce",
    )

    data["rating"] = pd.to_numeric(
        data["rating"],
        errors="coerce",
    )

    data["confidence"] = pd.to_numeric(
        data["confidence"],
        errors="coerce",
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

    for column in ["category", "category_source"]:
        data[column] = (
            data[column]
            .astype("string")
            .str.strip()
        )

    return data


# Load and prepare the currently selected dataset.
try:
    reviews = prepare_category_data(
        get_active_dataset()
    )

except Exception as exc:
    st.error(
        "Unable to load or prepare the selected category dataset."
    )

    with st.expander("Technical error details"):
        st.exception(exc)

    st.stop()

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
            "No historical category records are currently available."
        )

    st.stop()


# ============================================================
# 4. PAGE HEADER
# ============================================================

st.html("""
<div style="
    background: linear-gradient(115deg, #0B2F59 0%, #104B70 65%, #087F91 100%);
    padding: 28px 32px;
    border-radius: 14px;
    margin-bottom: 22px;

   
">
    <div style="
        color: #BCEFE5;
        font-size: 12px;
        font-weight: 600;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    ">
        CUSTOMER FEEDBACK ANALYTICS
    </div>

    <div style="
        color: white;
        font-size: 30px;
        font-weight: 700;
        margin-top: 8px;
    ">
        Category Dashboard
    </div>

    <div style="
        color: #E4F5F3;
        font-size: 14px;
        margin-top: 8px;
    ">
        Analyze customer feedback across different application categories.
    </div>
</div>
""")

st.caption(
    "Category assignments may originate from human annotations "
    "or machine learning predictions. Their sources are retained "
    "throughout the analysis."
)


# ============================================================
# 5. SHARED FILTERS
# ============================================================

st.subheader("Explore category feedback")

filter_col1, filter_col2, filter_col3 = st.columns(3)

available_apps = sorted(
    reviews["app_name"].dropna().unique().tolist()
)

with filter_col1:
    selected_apps = st.multiselect(
        "Banking Application",
        options=available_apps,
        default=available_apps,
        key="category_app_filter",
        help="Select the applications to include.",
    )

# Preserve the supported assignment sources.
SOURCE_LABELS = {
    "human_annotated": "Human Annotated",
    "model_prediction": "Model Predicted",
    "unlabelled": "Unlabelled",
}

available_sources = [
    source
    for source in SOURCE_LABELS
    if source in reviews["category_source"].dropna().unique()
]

with filter_col2:
    selected_sources = st.multiselect(
        "Category Assignment Source",
        options=available_sources,
        default=available_sources,
        format_func=lambda source: SOURCE_LABELS.get(
            source, source
        ),
        key="category_source_filter",
        help="Select the category assignment sources to include.",
    )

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
            key="category_date_filter",
        )
    else:
        selected_dates = (None, None)
        st.caption("No valid review dates available.")

# Apply all filters consistently.
filtered_reviews = reviews[
    reviews["app_name"].isin(selected_apps)
    & reviews["category_source"].isin(selected_sources)
].copy()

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
            end_date,
        )
    ]

elif not valid_dates.empty:
    filtered_reviews = filtered_reviews[
        filtered_reviews["review_date"].notna()
    ]

# Retain approved category assignments for category analysis.
classified_reviews = filtered_reviews[
    filtered_reviews["category"].isin(CATEGORIES)
].copy()

st.caption(
    f"Showing **{len(filtered_reviews):,}** reviews, "
    f"including **{len(classified_reviews):,}** classified reviews."
)

if filtered_reviews.empty:
    st.warning(
        "No reviews match the selected filters. "
        "Adjust your selections to continue."
    )
    st.stop()


# ============================================================
# 6. SHARED CALCULATIONS
# ============================================================

total_reviews = len(filtered_reviews)
total_classified = len(classified_reviews)

human_reviews = classified_reviews[
    classified_reviews["category_source"] == "human_annotated"
]

model_reviews = classified_reviews[
    classified_reviews["category_source"] == "model_prediction"
]

unclassified_count = total_reviews - total_classified

category_counts = (
    classified_reviews["category"]
    .value_counts()
    .reindex(CATEGORIES, fill_value=0)
)

source_counts = pd.Series({
    "Human Annotated": len(human_reviews),
    "Model Predicted": len(model_reviews),
})

VALID_CATEGORY_SOURCES = [
    "human_annotated",
    "model_prediction",
    "unlabelled",
]

invalid_categories = (
    filtered_reviews["category"].notna()
    & ~filtered_reviews["category"].isin(CATEGORIES)
)

invalid_sources = (
    filtered_reviews["category_source"].notna()
    & ~filtered_reviews["category_source"].isin(
        VALID_CATEGORY_SOURCES
    )
)


# ============================================================
# 7. DASHBOARD TABS
# ============================================================

overview_tab, distribution_tab, application_tab, trends_tab, quality_tab = (
    st.tabs([
        "Overview",
        "Distribution",
        "By Application",
        "Trends",
        "Data Quality",
    ])
)


# ============================================================
# 8. CATEGORY OVERVIEW
# ============================================================

with overview_tab:

    st.subheader("Classification Overview")

    metric1, metric2, metric3, metric4 = st.columns(4)

    render_metric_card(
        metric1,
        "Total Reviews",
        f"{total_reviews:,}",
    )

    render_metric_card(
        metric2,
        "Classified Reviews",
        f"{total_classified:,}",
    )

    render_metric_card(
        metric3,
        "Human Annotated",
        f"{len(human_reviews):,}",
    )

    render_metric_card(
        metric4,
        "Model Predicted",
        f"{len(model_reviews):,}",
    )

    st.divider()

    coverage_col, source_col = st.columns(2)

    with coverage_col:

        st.markdown("**Classification Coverage**")

        coverage_data = pd.Series({
            "Classified": total_classified,
            "Unclassified": unclassified_count,
        })

        st.bar_chart(coverage_data)

    with source_col:

        st.markdown("**Category Assignment Sources**")

        st.bar_chart(source_counts)

    st.divider()

    if total_classified > 0:

        most_common = category_counts.idxmax()

        col1, col2 = st.columns(2)

        render_metric_card(
            col1,
            "Most Reported Category",
            most_common,
        )

        render_metric_card(
            col2,
            "Reviews in This Category",
            f"{category_counts.max():,}",
        )

    st.caption(
        "Human annotations take priority over model predictions "
        "in the final deployment dataset. The figures represent "
        "the final category sources recorded for the selected reviews."
    )


# ============================================================
# 9. CATEGORY DISTRIBUTION
# ============================================================

with distribution_tab:

    st.subheader("Distribution Across Approved Categories")

    if classified_reviews.empty:

        st.info("No classified reviews are available for this analysis.")

    else:

        distribution = pd.DataFrame({
            "Category": category_counts.index,
            "Review Count": category_counts.values,
        })

        distribution["Percentage (%)"] = (
            distribution["Review Count"]
            / total_classified * 100
        )

        distribution = (
            distribution
            .sort_values("Review Count", ascending=False)
            .reset_index(drop=True)
        )

        st.markdown("**Review Distribution**")

        st.bar_chart(
            distribution.set_index("Category")[["Review Count"]]
        )

        st.markdown("**Category Distribution Summary**")

        st.dataframe(
            distribution.style.format({
                "Review Count": "{:,.0f}",
                "Percentage (%)": "{:.2f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

        highest = distribution.iloc[0]
        lowest = distribution.iloc[-1]

        observation_col1, observation_col2 = st.columns(2)

        render_metric_card(
            observation_col1,
            "Most Reported Category",
            highest["Category"],
            f'{highest["Percentage (%)"]:.2f}% of classified reviews',
        )

        render_metric_card(
            observation_col2,
            "Least Reported Category",
            lowest["Category"],
            f'{lowest["Percentage (%)"]:.2f}% of classified reviews',
        )

        st.caption(
            "Category percentages use classified reviews as the "
            "denominator. Review frequency does not necessarily "
            "represent the prevalence of issues among all banking customers."
        )


# ============================================================
# 10. CATEGORY BREAKDOWN BY APPLICATION
# ============================================================

with application_tab:

    st.subheader("Category Distribution by Application")

    if classified_reviews.empty:

        st.info("No classified application reviews are available.")

    else:

        app_category_counts = pd.crosstab(
            classified_reviews["app_name"],
            classified_reviews["category"],
        ).reindex(
            columns=CATEGORIES,
            fill_value=0,
        )

        app_category_percentages = (
            app_category_counts
            .div(
                app_category_counts.sum(axis=1).replace(0, pd.NA),
                axis=0,
            )
            .mul(100)
            .fillna(0)
        )

        st.markdown("**Review Counts by Application**")

        st.bar_chart(app_category_counts)

        st.markdown("**Category Percentages Within Each Application**")

        st.bar_chart(app_category_percentages)

        # Prepare the detailed comparison table.
        app_summary = (
            app_category_counts
            .reset_index()
            .melt(
                id_vars="app_name",
                var_name="Category",
                value_name="Review Count",
            )
            .rename(columns={"app_name": "Application"})
        )

        percentage_summary = (
            app_category_percentages
            .reset_index()
            .melt(
                id_vars="app_name",
                var_name="Category",
                value_name="Percentage (%)",
            )
            .rename(columns={"app_name": "Application"})
        )

        app_summary = app_summary.merge(
            percentage_summary,
            on=["Application", "Category"],
            how="left",
        )

        st.markdown("**Application Category Summary**")

        st.dataframe(
            app_summary.style.format({
                "Review Count": "{:,.0f}",
                "Percentage (%)": "{:.2f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

        # Most frequently reported category per application.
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
                ],
            })

        st.markdown("**Most Reported Category per Application**")

        st.dataframe(
            pd.DataFrame(most_reported_rows).style.format({
                "Review Count": "{:,.0f}",
                "Percentage (%)": "{:.2f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "Application percentages use each application's "
            "classified reviews as the denominator. This allows "
            "comparison across applications with different review volumes."
        )


# ============================================================
# 11. CATEGORY TRENDS OVER TIME
# ============================================================

with trends_tab:

    st.subheader("Monthly Category Trends")

    trend_df = classified_reviews.dropna(
        subset=["review_date"]
    ).copy()

    if trend_df.empty:

        st.info(
            "No classified reviews with valid dates are available "
            "for monthly trend analysis."
        )

    else:

        trend_df["Review Month"] = (
            trend_df["review_date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_counts = pd.crosstab(
            trend_df["Review Month"],
            trend_df["category"],
        ).reindex(
            columns=CATEGORIES,
            fill_value=0,
        ).sort_index()

        monthly_totals = monthly_counts.sum(axis=1)

        monthly_percentages = (
            monthly_counts
            .div(
                monthly_totals.replace(0, pd.NA),
                axis=0,
            )
            .mul(100)
            .fillna(0)
        )

        st.markdown("**Monthly Review Volume by Category**")

        st.line_chart(monthly_counts)

        st.markdown("**Monthly Category Distribution (%)**")

        st.line_chart(monthly_percentages)

        monthly_summary = (
            monthly_counts
            .reset_index()
            .melt(
                id_vars="Review Month",
                var_name="Category",
                value_name="Review Count",
            )
            .rename(columns={"Review Month": "Month"})
        )

        monthly_summary["Percentage (%)"] = (
            monthly_summary.apply(
                lambda row: (
                    row["Review Count"]
                    / monthly_totals.loc[row["Month"]] * 100
                    if monthly_totals.loc[row["Month"]] > 0
                    else 0
                ),
                axis=1,
            )
        )

        st.markdown("**Monthly Category Summary**")

        st.dataframe(
            monthly_summary.style.format({
                "Review Count": "{:,.0f}",
                "Percentage (%)": "{:.2f}%",
            }),
            use_container_width=True,
            hide_index=True,
        )

        render_metric_card(
            st.columns(1)[0],
            "Months Covered",
            f"{len(monthly_counts):,}",
        )

        st.caption(
            "Monthly percentages use classified reviews with valid "
            "dates in each month as the denominator. Trends describe "
            "observed review patterns and do not establish causation."
        )


# ============================================================
# 12. CATEGORY DATA QUALITY
# ============================================================

with quality_tab:

    st.subheader("Category Data Quality")

    quality_fields = [
        "review_text",
        "app_name",
        "review_date",
        "category",
        "category_source",
        "confidence",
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
                available / total_reviews * 100
                if total_reviews > 0
                else 0
            ),
        })

    quality_summary = pd.DataFrame(quality_rows)

    quality_col1, quality_col2 = st.columns(2)

    render_metric_card(
        quality_col1,
        "Records in Selected Dataset",
        f"{total_reviews:,}",
    )

    render_metric_card(
        quality_col2,
        "Classified Records",
        f"{total_classified:,}",
    )

    st.divider()

    st.markdown("**Data Completeness**")

    st.dataframe(
        quality_summary.style.format({
            "Available Records": "{:,.0f}",
            "Missing Records": "{:,.0f}",
            "Completeness (%)": "{:.2f}%",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    validation_col1, validation_col2 = st.columns(2)

    with validation_col1:

        st.markdown("**Category Source Breakdown**")

        source_breakdown = (
            filtered_reviews["category_source"]
            .fillna("Missing")
            .value_counts()
        )

        st.bar_chart(source_breakdown)

    with validation_col2:

        st.markdown("**Category Validation**")

        validation_summary = pd.DataFrame({
            "Validation": [
                "Approved category",
                "Unrecognized category",
                "Approved category source",
                "Unrecognized category source",
            ],
            "Records": [
                filtered_reviews["category"].isin(CATEGORIES).sum(),
                int(invalid_categories.sum()),
                filtered_reviews["category_source"].isin(
                    VALID_CATEGORY_SOURCES
                ).sum(),
                int(invalid_sources.sum()),
            ],
        })

        st.dataframe(
            validation_summary,
            use_container_width=True,
            hide_index=True,
        )

    if not invalid_categories.any() and not invalid_sources.any():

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
# 13. FOOTER
# ============================================================

st.divider()

st.caption(
    "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
)




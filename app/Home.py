
"""
Sauti Insights - Application Home Dashboard
"""

from pathlib import Path
import sys
import base64

import streamlit as st


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"


# ==================================================
# 2. STREAMLIT CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Sauti Insights | Home",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# 3. APPLICATION UTILITIES
# ==================================================

from app.utils.data_loader import (
    load_historical_reviews,
    load_model_metrics,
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


# ==================================================
# 5. HOME DASHBOARD STYLING
# ==================================================

st.markdown(
    """
    <style>

    /* Main content spacing */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    /* Hero section */
    .home-hero {
        background: linear-gradient(
            115deg,
            #0B2F59 0%,
            #104B70 65%,
            #087F91 100%
        );
        padding: 30px 34px;
        border-radius: 18px;
        margin-bottom: 25px;
        color: white;
        position: relative;
        overflow: hidden;
    }

    .hero-eyebrow {
        color: #5DE0C0;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.4px;
        margin-bottom: 12px;
    }

    .hero-title {
        color: #FFFFFF;
        font-size: 34px;
        font-weight: 750;
        line-height: 1.2;
        margin: 0 0 12px 0;
    }

    .hero-description {
        color: #DCEAF5;
        font-size: 15px;
        line-height: 1.7;
        max-width: 720px;
        margin: 0;
    }

    .hero-tagline {
        color: #8DEBD4;
        font-size: 13px;
        font-weight: 600;
        margin-top: 17px;
    }

    /* Dashboard section headings */
    .section-heading {
        color: #0B2F59;
        font-size: 20px;
        font-weight: 700;
        margin-top: 8px;
        margin-bottom: 3px;
    }

    .section-description {
        color: #718096;
        font-size: 13px;
        margin-bottom: 15px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        border-bottom: 1px solid #E5EAF0;
    }

    .stTabs [data-baseweb="tab"] {
        height: 45px;
        padding: 0 18px;
        font-weight: 600;
        color: #52657A;
    }

    .stTabs [aria-selected="true"] {
        color: #087F91 !important;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #08B99C;
    }

    /* Content surfaces */
    .home-surface {
        background: #FFFFFF;
        border: 1px solid #E6ECF2;
        border-radius: 13px;
        padding: 18px;
    }

    /* Footer */
    .home-footer {
        border-top: 1px solid #E5EAF0;
        padding-top: 15px;
        margin-top: 30px;
        color: #8492A6;
        font-size: 12px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# 6. LOAD LOGO
# ==================================================

logo_base64 = None

if LOGO_PATH.exists():

    with open(LOGO_PATH, "rb") as logo_file:

        logo_base64 = base64.b64encode(
            logo_file.read()
        ).decode("utf-8")


# ==================================================
# 7. HERO SECTION
# ==================================================

hero_logo = ""

if logo_base64:

    hero_logo = f"""
        <img
            src="data:image/png;base64,{logo_base64}"
            alt="Sauti Insights logo"
            style="
                width: 65px;
                height: 65px;
                object-fit: contain;
                margin-bottom: 12px;
            "
        >
    """

hero_html = f"""
<div class="home-hero">

    {hero_logo} <h1 class="hero-title">Sauti Insights</h1>

    <div class="hero-eyebrow">
        KENYAN DIGITAL BANKING CUSTOMER VOICE INTELLIGENCE
    </div>

    <h1 class="hero-title">
        Hear the customer.<br>
        Understand the experience.
    </h1>

    <p class="hero-description">
        Discover what customers are saying about digital banking.
        Identify recurring issues, understand customer experiences
        and turn feedback into actionable insights.
    </p>

    <div class="hero-tagline">
        AI-powered customer voice intelligence
    </div>

</div>
"""

st.html(hero_html)


# ==================================================
# 8. LOAD DEPLOYMENT DATA
# ==================================================

try:

    reviews = load_historical_reviews()
    metrics = load_model_metrics()

    if reviews.empty:
        st.warning("No historical review data is currently available.")
        st.stop()

    required_columns = [
        "category_source",
        "app_name",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in reviews.columns
    ]

    if missing_columns:

        raise ValueError(
            f"Missing required review columns: {missing_columns}"
        )


    # ==================================================
    # 9. CALCULATE PROJECT STATISTICS
    # ==================================================

    total_reviews = len(reviews)

    human_count = int(
        (reviews["category_source"] == "human_annotated").sum()
    )

    prediction_count = int(
        (reviews["category_source"] == "model_prediction").sum()
    )

    app_count = reviews["app_name"].nunique()

    human_percentage = (
        human_count / total_reviews * 100
        if total_reviews else 0
    )

    prediction_percentage = (
        prediction_count / total_reviews * 100
        if total_reviews else 0
    )


    # ==================================================
    # 10. KPI OVERVIEW
    # ==================================================

    st.markdown(
        '<div class="section-heading">Project Overview</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            A snapshot of the customer feedback available on the platform.
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(4, gap="medium")

    render_metric_card(
        cols[0],
        "Historical Reviews",
        f"{total_reviews:,}",
        "Total reviews available",
    )

    render_metric_card(
        cols[1],
        "Human Annotations",
        f"{human_count:,}",
        "Human-labelled reviews",
    )

    render_metric_card(
        cols[2],
        "Model Predictions",
        f"{prediction_count:,}",
        "Model-labelled reviews",
    )

    render_metric_card(
        cols[3],
        "Banking Applications",
        str(app_count),
        "Applications represented",
    )


    # ==================================================
    # 11. ANALYTICS TABS
    # ==================================================

    st.markdown(
        '<div class="section-heading">Explore Your Analytics</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-description">
            Explore the data coverage, banking applications
            and model evaluation results.
        </div>
        """,
        unsafe_allow_html=True,
    )

    overview_tab, applications_tab, model_tab = st.tabs(
        [
            "Overview",
            "Application Coverage",
            "Model Performance",
        ]
    )


    # ==================================================
    # TAB 1: OVERVIEW
    # ==================================================

    with overview_tab:

        left, right = st.columns(
            [1.15, 1],
            gap="large",
        )

        # ----------------------------------------------
        # REVIEW DATA COMPOSITION
        # ----------------------------------------------

        with left:

            st.markdown("#### Review Data Composition")

            st.caption(
                "Distribution of human annotations and model predictions."
            )

            composition = {
                "Review Source": [
                    "Human Annotations",
                    "Model Predictions",
                ],
                "Reviews": [
                    human_count,
                    prediction_count,
                ],
            }

            composition_df = (
                __import__("pandas")
                .DataFrame(composition)
                .set_index("Review Source")
            )

            st.bar_chart(
                composition_df,
                color="#08B99C",
                horizontal=True,
            )

            st.caption(
                f"{human_percentage:.1f}% human-annotated · "
                f"{prediction_percentage:.1f}% model-predicted"
            )


        # ----------------------------------------------
        # PLATFORM SUMMARY
        # ----------------------------------------------

        with right:

            st.markdown("#### Platform Summary")

            st.markdown(
                """
                Sauti Insights transforms digital banking
                customer reviews into structured information
                that helps identify customer experience
                patterns and recurring service issues.
                """
            )

            st.markdown("---")

            st.markdown("**What you can explore**")

            st.markdown(
                """
                - Customer sentiment and satisfaction
                - Recurring banking service issues
                - Customer feedback trends
                - Comparative application performance
                - Classification of new customer reviews
                """
            )


    # ==================================================
    # TAB 2: APPLICATION COVERAGE
    # ==================================================

    with applications_tab:

        st.markdown("#### Banking Application Coverage")

        st.caption(
            "Explore the distribution of historical reviews "
            "across the supported banking applications."
        )

        app_summary = (
            reviews.groupby("app_name", dropna=False)
            .size()
            .rename("Reviews")
            .reset_index()
            .sort_values("Reviews", ascending=False)
        )

        app_summary["Share (%)"] = (
            app_summary["Reviews"] / total_reviews * 100
        ).round(1)

        chart_col, summary_col = st.columns(
            [1.2, 1],
            gap="large",
        )

        with chart_col:

            st.markdown("**Review distribution**")

            chart_data = (
                app_summary
                .assign(
                    Application=app_summary["app_name"].fillna(
                        "Unknown"
                    )
                )
                .set_index("Application")[["Reviews"]]
            )

            st.bar_chart(
                chart_data,
                color="#16B8C8",
                horizontal=True,
            )

        with summary_col:

            st.markdown("**Application statistics**")

            st.dataframe(
                app_summary.rename(
                    columns={
                        "app_name": "Application",
                    }
                ),
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Reviews": st.column_config.NumberColumn(
                        "Reviews",
                        format="%d",
                    ),
                    "Share (%)": st.column_config.NumberColumn(
                        "Share (%)",
                        format="%.1f%%",
                    ),
                },
            )

            st.caption(
                f"{app_count} banking applications represented "
                f"in {total_reviews:,} historical reviews."
            )


    # ==================================================
    # TAB 3: MODEL PERFORMANCE
    # ==================================================

    with model_tab:

        st.markdown("#### Model Evaluation Snapshot")

        st.caption(
            "Performance indicators from the model's "
            "frozen evaluation dataset."
        )

        summary = metrics["summary"]

        macro_f1 = summary["macro_f1"]
        accuracy = summary["accuracy"]

        metric_col1, metric_col2 = st.columns(2)

        with metric_col1:

            st.metric(
                label="Macro F1-Score",
                value=f"{macro_f1:.3f}",
                help=(
                    "Macro F1 calculates the F1-score for each "
                    "class and averages them equally."
                ),
            )

        with metric_col2:

            st.metric(
                label="Accuracy",
                value=f"{accuracy:.1%}",
                help=(
                    "Proportion of correctly classified "
                    "reviews in the evaluation dataset."
                ),
            )

        st.markdown("---")

        st.markdown("**Evaluation context**")

        st.info(
            """
            These metrics describe the frozen 308-review
            test evaluation of the development model.

            They do not represent an independent test of
            the final model retrained on all 1,500
            human-labelled reviews.
            """
        )


    # ==================================================
    # 12. FOOTER
    # ==================================================

    st.markdown(
        """
        <div class="home-footer">
            Sauti Insights · Kenyan Digital Banking Customer Voice Intelligence
        </div>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# 13. ERROR HANDLING
# ==================================================

except Exception as exc:

    st.error(
        "Unable to load the dashboard resources. "
        "Please check the deployment data and configuration."
    )

    with st.expander("Technical error details"):

        st.exception(exc)



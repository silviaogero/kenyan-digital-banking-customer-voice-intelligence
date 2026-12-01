
"""
Sauti Insights - Application Home Page
"""

from pathlib import Path
import sys
import base64



# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"


# --------------------------------------------------
# STREAMLIT CONFIGURATION
# --------------------------------------------------

import streamlit as st

st.set_page_config(
    page_title="Sauti Insights",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --------------------------------------------------
# APPLICATION UTILITIES
# --------------------------------------------------

from app.utils.data_loader import (
    load_historical_reviews,
    load_model_metrics,
)

from app.utils.ui import (
    apply_app_style,
    render_sidebar,
    render_metric_card,
)


# --------------------------------------------------
# GLOBAL STYLING AND NAVIGATION
# --------------------------------------------------

apply_app_style()
render_sidebar()


# --------------------------------------------------
# LOAD APPLICATION LOGO
# --------------------------------------------------

if not LOGO_PATH.exists():

    st.error(
        f"Sauti Insights logo not found: {LOGO_PATH}"
    )
    st.stop()

with open(LOGO_PATH, "rb") as logo_file:

    logo_base64 = base64.b64encode(
        logo_file.read()
    ).decode("utf-8")


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------
# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

hero_html = f"""
<div style="
    background: #142B4A;
    padding: 20px 22px;
    border-radius: 17px;
    margin-bottom: 25px;
    color: white;
">

    <div style="
        color: #BFDBFE;
        font-size: 14px;
        font-weight: 700;
        margin-bottom: 12px;
    ">
        KENYAN DIGITAL BANKING CUSTOMER VOICE INTELLIGENCE
    </div>

    <div style="
        display: flex;
        align-items: center;
        gap: 16px;
        margin-bottom: 12px;
    ">

        <div style="
            width: 80px;
            height: 80px;
            min-width: 80px;
            background: #159D91;
            border-radius: 20px;
            display: flex;
            align-items: center;
            justify-content: center;
        ">
            <img
                src="data:image/png;base64,{logo_base64}"
                alt="Sauti Insights"
                style="
                    width: 58px;
                    height: 58px;
                    object-fit: contain;
                "
            >
        </div>

        <h1 style="
            color: white;
            font-size: 2.5rem;
            font-weight: 750;
            margin: 0;
            line-height: 1.2;
        ">
            Sauti Insights
        </h1>

    </div>

    <p style="
        color: #F1F5F9;
        font-size: 17px;
        line-height: 1.6;
        margin: 0;
    ">
        Understand customer experiences, identify recurring banking issues,
        and explore what customers are saying about digital banking services.
    </p>

</div>
"""

st.html(hero_html)



# --------------------------------------------------
# LOAD DEPLOYMENT DATA
# --------------------------------------------------

try:

    reviews = load_historical_reviews()
    metrics = load_model_metrics()

    # ----------------------------------------------
    # REVIEW STATISTICS
    # ----------------------------------------------

    total_reviews = len(reviews)

    human_count = int(
        (reviews["category_source"] == "human_annotated").sum()
    )

    prediction_count = int(
        (reviews["category_source"] == "model_prediction").sum()
    )

    app_count = reviews["app_name"].nunique()


    # ----------------------------------------------
    # KEY PERFORMANCE INDICATORS
    # ----------------------------------------------

    st.markdown("### Project Overview")

    cols = st.columns(4)

    render_metric_card(
        cols[0],
        "Historical Reviews",
        f"{total_reviews:,}",
        "All available historical reviews",
    )

    render_metric_card(
        cols[1],
        "Human Annotations",
        f"{human_count:,}",
        "Reviews labelled by human annotators",
    )

    render_metric_card(
        cols[2],
        "Model Predictions",
        f"{prediction_count:,}",
        "Predictions for unlabelled reviews",
    )

    render_metric_card(
        cols[3],
        "Banking Applications",
        str(app_count),
        "Applications represented",
    )


    # ----------------------------------------------
    # APPLICATION INTRODUCTION
    # ----------------------------------------------

    st.markdown("### Explore Sauti Insights")

    st.write(
        """
        Sauti Insights is an AI-powered customer voice intelligence
        platform designed to analyse customer reviews from Kenya's
        digital banking applications.

        Explore historical customer feedback, identify recurring
        issues, understand sentiment patterns, compare banking
        applications and classify new customer reviews.
        """
    )


    # ----------------------------------------------
    # APPLICATION COVERAGE
    # ----------------------------------------------

    left, right = st.columns([1.15, 1])

    with left:

        st.markdown("#### Applications Covered")

        app_summary = (
            reviews.groupby("app_name", dropna=False)
            .size()
            .rename("Reviews")
            .reset_index()
            .sort_values("Reviews", ascending=False)
        )

        st.dataframe(
            app_summary,
            use_container_width=True,
            hide_index=True,
        )


    # ----------------------------------------------
    # MODEL PERFORMANCE SNAPSHOT
    # ----------------------------------------------

    with right:

        st.markdown("#### Model Evaluation Snapshot")

        summary = metrics["summary"]

        metric_col1, metric_col2 = st.columns(2)

        metric_col1.metric(
            "Macro F1",
            f'{summary["macro_f1"]:.3f}',
        )

        metric_col2.metric(
            "Accuracy",
            f'{summary["accuracy"]:.1%}',
        )

        st.caption(
            """
            These metrics describe the frozen 308-review test
            evaluation of the development model, not an independent
            test of the final model retrained on all 1,500
            human-labelled reviews.
            """
        )


    # ----------------------------------------------
    # FOOTER
    # ----------------------------------------------

    st.markdown("---")

    st.caption(
        "Sauti Insights | Kenyan Digital Banking Customer Voice Intelligence"
    )


except Exception as exc:

    st.error(
        "The application could not load its deployment resources."
    )

    st.exception(exc)


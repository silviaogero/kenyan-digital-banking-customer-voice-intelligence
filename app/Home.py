"""
Sauti Insights - Product Home
A product-focused landing page for the Kenyan Digital Banking Customer Voice
Intelligence platform.
"""

from pathlib import Path
import sys

import streamlit as st

# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

LOGO_PATH = PROJECT_ROOT / "app" / "assets" / "streamlitlogo.png"

st.set_page_config(
    page_title="Sauti Insights | Home",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

from app.utils.data_loader import load_historical_reviews
from app.utils.ui import apply_app_style, render_sidebar

# ==================================================
# 2. SHARED APPLICATION STYLING
# ==================================================

apply_app_style()
render_sidebar()

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
    }

    .home-hero {
        background: linear-gradient(115deg, #0B2F59 0%, #104B70 65%, #087F91 100%);
        padding: 32px 36px;
        border-radius: 18px;
        margin-bottom: 26px;
        color: #FFFFFF;
    }

    .hero-eyebrow {
        color: #5DE0C0;
        font-size: 11px;
        font-weight: 750;
        letter-spacing: 1.5px;
        margin-bottom: 12px;
    }

    .hero-title {
        color: #FFFFFF;
        font-size: 36px;
        line-height: 1.2;
        font-weight: 750;
        margin: 0 0 12px 0;
    }

    .hero-description {
        color: #DCEAF5;
        font-size: 15px;
        line-height: 1.75;
        max-width: 780px;
        margin: 0;
    }

    .hero-tagline {
        color: #8DEBD4;
        font-size: 13px;
        font-weight: 650;
        margin-top: 18px;
    }

    .section-kicker {
        color: #078779;
        font-size: 10px;
        font-weight: 750;
        letter-spacing: 1.3px;
        text-transform: uppercase;
        margin-bottom: 5px;
    }

    .section-heading {
        color: #0B2F59;
        font-size: 21px;
        font-weight: 750;
        margin: 0 0 5px 0;
    }

    .section-description {
        color: #718096;
        font-size: 13px;
        line-height: 1.65;
        margin-bottom: 17px;
    }

    .capability-row {
        display: flex;
        align-items: center;
        gap: 14px;
        background: #FFFFFF;
        border: 1px solid #E5EAF0;
        border-radius: 12px;
        padding: 13px 16px;
        margin-bottom: 9px;
    }

    .capability-icon {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        flex: 0 0 38px;
        width: 38px;
        height: 38px;
        border-radius: 10px;
        background: #EAF7F5;
        color: #087F78;
        font-size: 18px;
    }

    .capability-copy {
        min-width: 0;
    }

    .capability-title {
        color: #0B2F59;
        font-size: 14px;
        font-weight: 750;
        margin-bottom: 3px;
    }

    .capability-description {
        color: #718096;
        font-size: 12px;
        line-height: 1.5;
    }

    .snapshot-card {
        background: #F3F7FB;
        border: 1px solid #E5EAF0;
        border-radius: 13px;
        padding: 15px 17px;
        height: 100%;
    }

    .snapshot-value {
        color: #0B2F59;
        font-size: 25px;
        font-weight: 750;
        line-height: 1.2;
    }

    .snapshot-label {
        color: #718096;
        font-size: 11px;
        margin-top: 5px;
    }

    .workflow-step {
        background: #FFFFFF;
        border: 1px solid #E5EAF0;
        border-radius: 12px;
        padding: 16px;
        height: 100%;
    }

    .workflow-number {
        color: #078779;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 1px;
        margin-bottom: 9px;
    }

    .workflow-title {
        color: #0B2F59;
        font-size: 14px;
        font-weight: 750;
        margin-bottom: 6px;
    }

    .workflow-description {
        color: #718096;
        font-size: 12px;
        line-height: 1.55;
    }

    .app-chip {
        display: inline-block;
        background: #F3F7FB;
        border: 1px solid #E5EAF0;
        color: #35516F;
        padding: 7px 11px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 650;
        margin: 3px 5px 3px 0;
    }

    .closing-panel {
        background: #EAF5F4;
        border: 1px solid #D4EAE6;
        border-radius: 14px;
        padding: 20px 22px;
    }

    .closing-title {
        color: #0B2F59;
        font-size: 17px;
        font-weight: 750;
        margin-bottom: 5px;
    }

    .closing-description {
        color: #526B7D;
        font-size: 13px;
        line-height: 1.6;
    }

    .home-footer {
        border-top: 1px solid #E5EAF0;
        padding-top: 15px;
        margin-top: 30px;
        color: #8492A6;
        font-size: 12px;
    }

    div[data-testid="stPageLink"] a {
        border-radius: 9px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==================================================
# 3. HERO — PRODUCT INTRODUCTION
# ==================================================

logo_html = ""
if LOGO_PATH.exists():
    import base64

    with open(LOGO_PATH, "rb") as logo_file:
        logo_data = base64.b64encode(logo_file.read()).decode("utf-8")

    logo_html = (
        f'<img src="data:image/png;base64,{logo_data}" '
        'alt="Sauti Insights logo" '
        'style="width:58px;height:58px;object-fit:contain;margin-bottom:12px;">'
    )

st.html(
    f"""
    <div class="home-hero">
        {logo_html}
        <div class="hero-eyebrow">
            KENYAN DIGITAL BANKING CUSTOMER VOICE INTELLIGENCE
        </div>
        <h1 class="hero-title">
            Hear the customer.<br>
            Understand the experience.
        </h1>
        <p class="hero-description">
            Sauti Insights turns customer reviews of digital banking
            applications into structured feedback and meaningful intelligence.
            Explore customer sentiment, uncover recurring service issues,
            compare experiences and classify new feedback.
        </p>
        <div class="hero-tagline">
            AI-powered customer voice intelligence
        </div>
    </div>
    """
)

# ==================================================
# 4. LIVE INTELLIGENCE SNAPSHOT
# ==================================================

st.markdown(
    """
    <div class="section-kicker">THE PLATFORM AT A GLANCE</div>
    <div class="section-heading">Customer voice, brought into focus</div>
    <div class="section-description">
        A lightweight view of the data currently available to explore.
        Detailed historical analysis is available in the analytics sections.
    </div>
    """,
    unsafe_allow_html=True,
)

total_reviews = None
application_names = []

try:
    reviews = load_historical_reviews()

    if reviews is not None and not reviews.empty:
        total_reviews = len(reviews)

        if "app_name" in reviews.columns:
            application_names = sorted(
                reviews["app_name"]
                .dropna()
                .astype(str)
                .unique()
                .tolist()
            )
except Exception:
    # Keep the product landing page usable if the dataset is temporarily
    # unavailable; show an explicit unavailable state in the snapshot.
    total_reviews = None
    application_names = []

snapshot_cols = st.columns(3, gap="medium")

snapshot_values = [
    (
        f"{total_reviews:,}" if total_reviews is not None else "—",
        "Customer reviews available",
    ),
    (
        str(len(application_names)) if application_names else "—",
        "Banking applications represented",
    ),
    (
        "7",
        "Supported feedback categories",
    ),
]

for column, (value, label) in zip(snapshot_cols, snapshot_values):
    column.markdown(
        f"""
        <div class="snapshot-card">
            <div class="snapshot-value">{value}</div>
            <div class="snapshot-label">{label}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

if total_reviews is None:
    st.caption(
        "The dataset snapshot is temporarily unavailable. "
        "You can still explore the platform's available pages."
    )

# ==================================================
# ==================================================
# 5. PLATFORM CAPABILITIES
# ==================================================

st.markdown(
    """
    <div class="section-kicker">EXPLORE THE PLATFORM</div>
    <div class="section-heading">Explore customer intelligence</div>
    <div class="section-description">
        Three connected capabilities help turn digital banking feedback
        into a clearer understanding of customer experience.
    </div>
    """,
    unsafe_allow_html=True,
)

capabilities = [
    (
        "◉",
        "Understand customer experiences",
        "Explore sentiment, ratings, feedback categories and differences across banking applications.",
    ),
    (
        "▤",
        "Explore customer feedback",
        "Search, filter and inspect individual reviews to understand the experiences behind the data.",
    ),
    (
        "✳",
        "Apply machine learning",
        "Classify new reviews and contribute additional review data for analysis.",
    ),
]

for icon, title, description in capabilities:
    st.markdown(
        f"""
        <div class="capability-row">
            <div class="capability-icon">{icon}</div>
            <div class="capability-copy">
                <div class="capability-title">{title}</div>
                <div class="capability-description">{description}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# 6. HOW SAUTI INSIGHTS WORKS
# ==================================================

st.markdown("")
st.markdown(
    """
    <div class="section-kicker">THE INTELLIGENCE PROCESS</div>
    <div class="section-heading">How customer voice becomes intelligence</div>
    <div class="section-description">
        The platform supports a workflow that moves from raw feedback
        to structured customer experience insights.
    </div>
    """,
    unsafe_allow_html=True,
)

workflow = [
    (
        "01 / COLLECT",
        "Gather feedback",
        "Bring customer reviews into the workspace from the available review dataset or through CSV upload.",
    ),
    (
        "02 / PREPARE",
        "Validate and prepare",
        "Check review data, standardise the required information and prepare records for analysis.",
    ),
    (
        "03 / UNDERSTAND",
        "Analyse experiences",
        "Explore sentiment, ratings, recurring categories and differences across banking applications.",
    ),
    (
        "04 / CLASSIFY",
        "Structure feedback",
        "Apply the trained classifier to identify the category most closely associated with a review.",
    ),
    (
        "05 / DISCOVER",
        "Explore insights",
        "Use the dashboards to investigate patterns and better understand customer experience.",
    ),
]

workflow_columns = st.columns(5, gap="small")

for column, (number, title, description) in zip(workflow_columns, workflow):
    with column:
        st.markdown(
            f"""
            <div class="workflow-step">
                <div class="workflow-number">{number}</div>
                <div class="workflow-title">{title}</div>
                <div class="workflow-description">{description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ==================================================
# 7. DATA COVERAGE
# ==================================================

st.markdown("")
st.markdown(
    """
    <div class="section-kicker">DATA COVERAGE</div>
    <div class="section-heading">Digital banking applications in focus</div>
    <div class="section-description">
        The current workspace brings together customer feedback from
        the banking applications represented in the available dataset.
    </div>
    """,
    unsafe_allow_html=True,
)

if application_names:
    import html

    chips_html = "".join(
        f'<span class="app-chip">{html.escape(name)}</span>'
        for name in application_names
    )
    st.markdown(chips_html, unsafe_allow_html=True)
else:
    st.info(
        "Application coverage will appear here when review data is available."
    )

# ==================================================
# 8. MODEL TRANSPARENCY AND NEXT STEPS
# ==================================================

st.markdown("")
st.markdown(
    """
    <div class="closing-panel">
        <div class="closing-title">Built on machine learning. Grounded in customer feedback.</div>
        <div class="closing-description">
            Automated classification helps organise large volumes of feedback,
            but model predictions are not a substitute for human judgement.
            Explore the Model Information page for the classifier architecture,
            evaluation evidence, supported categories and known limitations.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("")
st.markdown("#### Continue exploring")

nav_cols = st.columns(3, gap="medium")

with nav_cols[0]:
    st.page_link(
        "pages/1_Review_Explorer.py",
        label="Explore customer reviews",
        icon=":material/rate_review:",
        help="Search and inspect individual customer reviews.",
    )

with nav_cols[1]:
    st.page_link(
        "pages/2_Sentiment_Dashboard.py",
        label="Explore sentiment",
        icon=":material/insights:",
        help="Understand customer sentiment and rating patterns.",
    )

with nav_cols[2]:
    st.page_link(
        "pages/7_Model_Information.py",
        label="Understand the model",
        icon=":material/psychology:",
        help="Read about the classifier and its evaluation.",
    )

# ==================================================
# 9. FOOTER
# ==================================================

st.markdown(
    """
    <div class="home-footer">
        Sauti Insights · Kenyan Digital Banking Customer Voice Intelligence
    </div>
    """,
    unsafe_allow_html=True,
)

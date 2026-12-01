"""
Shared Sauti Insights interface styling and navigation.
"""

from pathlib import Path

import streamlit as st


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOGO_PATH = (
    PROJECT_ROOT
    / "app"
    / "assets"
    / "streamlitlogo.png"
)


# --------------------------------------------------
# APPLICATION NAVIGATION
# --------------------------------------------------

PAGES = [
    {
        "label": "Home",
        "path": "Home.py",
        "icon": "🏠",
        "section": "OVERVIEW",
    },
    {
        "label": "Review Explorer",
        "path": "pages/1_Review_Explorer.py",
        "icon": "🔎",
        "section": "ANALYTICS",
    },
    {
        "label": "Sentiment Dashboard",
        "path": "pages/2_Sentiment_Dashboard.py",
        "icon": "💬",
        "section": "ANALYTICS",
    },
    {
        "label": "Category Dashboard",
        "path": "pages/3_Category_Dashboard.py",
        "icon": "🧩",
        "section": "ANALYTICS",
    },
    {
        "label": "App Comparison",
        "path": "pages/4_App_Comparison.py",
        "icon": "📱",
        "section": "ANALYTICS",
    },
    {
        "label": "Single Review Classifier",
        "path": "pages/5_Single_Review_Classifier.py",
        "icon": "✍️",
        "section": "CLASSIFICATION",
    },
    {
        "label": "CSV Upload",
        "path": "pages/6_CSV_Upload.py",
        "icon": "📤",
        "section": "CLASSIFICATION",
    },
    {
        "label": "Model Information",
        "path": "pages/7_Model_Information.py",
        "icon": "🤖",
        "section": "ABOUT THE MODEL",
    },
]


# --------------------------------------------------
# GLOBAL APPLICATION STYLING
# --------------------------------------------------

def apply_app_style():

    st.markdown(
        """
        <style>

        /* --------------------------------
           GLOBAL LAYOUT
        -------------------------------- */

        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1450px;
        }

        h1, h2, h3 {
            color: #142B4A;
        }


        /* --------------------------------
           HIDE DEFAULT STREAMLIT NAVIGATION
        -------------------------------- */

        [data-testid="stSidebarNav"] {
            display: none !important;
        }


        /* --------------------------------
           SIDEBAR
        -------------------------------- */

        /* Compact sidebar top spacing */
        [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
            padding-top: 0 !important;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
            padding-top: 0.5rem !important;
        }

        /* Remove unnecessary top margin from first branding element */
        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            gap: 0.65rem;
        }

        /* Reduce excessive top spacing in sidebar */
        [data-testid="stSidebarContent"] {
            padding-top: 0 !important;
        }

        [data-testid="stSidebarUserContent"] {
            padding-top: 0.75rem !important;
        }

        /* Keep sidebar branding compact */
        [data-testid="stSidebar"] .block-container {
            padding-top: 0.5rem !important;
            padding-bottom: 1rem !important;
        }

        /* Sidebar logo spacing */
        [data-testid="stSidebar"] img {
            margin-top: 0 !important;
            margin-bottom: 0.25rem !important;
        }

        [data-testid="stSidebar"] {
            background-color: #F5F7FB;
            border-right: 1px solid #E5E7EB;
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
        }

        [data-testid="stSidebar"] hr {
            margin-top: 1.2rem;
            margin-bottom: 1.2rem;
            border-color: #DCE2EA;
        }

        .sidebar-section {
            color: #64748B;
            font-size: 0.78rem;
            font-weight: 750;
            letter-spacing: 0.07em;
            margin-top: 1.4rem;
            margin-bottom: 0.6rem;
        }

        [data-testid="stSidebar"] [data-testid="stPageLink"] {
            border-radius: 9px;
            transition: background-color 0.2s ease;
        }

        [data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
            background-color: #E5EDF8;
        }


        /* --------------------------------
           HERO SECTION
        -------------------------------- */

        .hero {
            padding: 2rem 2.2rem;
            border-radius: 18px;
            margin-bottom: 1.5rem;
            color: white;
            background: linear-gradient(
                115deg,
                #142B4A 0%,
                #1D4F91 65%,
                #0F9F91 100%
            );
        }


        .hero-eyebrow {
            color: #BFDBFE;
            font-size: 0.72rem;
            letter-spacing: 0.12em;
            font-weight: 700;
        }

        .hero-description {
            color: #E5EEF9;
            font-size: 1.05rem;
            max-width: 760px;
            margin-top: 0.7rem;
            margin-bottom: 0.25rem;
        }


        /* --------------------------------
           METRIC CARDS
        -------------------------------- */

        .metric-card {
            background: white;
            border: 1px solid #E5E7EB;
            border-radius: 14px;
            padding: 1rem 1.1rem;
            min-height: 112px;
        }

        .metric-label {
            color: #64748B;
            font-size: 0.82rem;
            font-weight: 600;
        }

        .metric-value {
            color: #142B4A;
            font-size: 1.8rem;
            font-weight: 750;
            margin-top: 0.25rem;
        }

        .metric-help {
            color: #94A3B8;
            font-size: 0.72rem;
            margin-top: 0.2rem;
        }


        /* --------------------------------
           RESPONSIVE HERO
        -------------------------------- */

        @media (max-width: 600px) {

            .hero {
                padding: 1.4rem;
            }

            .hero-logo {
                width: 70px;
                height: 70px;
            }

            .hero-title {
                font-size: 2rem;
            }

            .hero-brand {
                gap: 12px;
            }

        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

def render_sidebar():

    with st.sidebar:


# ----------------------------------------------
# COMPACT SIDEBAR BRANDING
# ----------------------------------------------

        logo_col, brand_col = st.columns(
            [0.28, 0.72],
            vertical_alignment="center",
            gap="small"
        )

        with logo_col:
            if LOGO_PATH.exists():
                st.image(
                    str(LOGO_PATH),
                    width=48
                )

        with brand_col:
            st.markdown(
                """
                <div style="
                    color: #142B4A;
                    font-size: 1.15rem;
                    font-weight: 750;
                    line-height: 1.2;
                    white-space: nowrap;
                ">
                    Sauti Insights
                </div>
                <div style="
                    color: #64748B;
                    font-size: 0.75rem;
                    margin-top: 5px;
                ">
                    Customer voice intelligence
                </div>
                """,
                unsafe_allow_html=True
            )

        st.divider()


        # Group pages by section
        current_section = None

        for page in PAGES:

            section = page["section"]

            if section != current_section:

                if section != "OVERVIEW":
                    st.markdown(
                        f"""
                        <div class="sidebar-section">
                            {section}
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                else:
                    st.markdown(
                        """
                        <div class="sidebar-section">
                            OVERVIEW
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                current_section = section

            st.page_link(
                page["path"],
                label=page["label"],
                icon=page["icon"],
            )


# --------------------------------------------------
# REUSABLE KPI METRIC CARD
# --------------------------------------------------


def render_metric_card(column, label, value, help_text=""):

    with column.container(border=True):

        st.markdown(
            f"**{label}**"
        )

        st.markdown(
            f"""
            <h2 style="
                color: #142B4A;
                font-size: 1.9rem;
                font-weight: 750;
                margin: 0.4rem 0;
            ">
                {value}
            </h2>
            """,
            unsafe_allow_html=True,
        )

        st.caption(help_text)



"""
Shared Sauti Insights interface styling and navigation.

Provides:
- Global application styling
- Compact sidebar branding
- Monochrome Material navigation icons
- Responsive grouped navigation
- Reusable KPI metric cards
"""

from pathlib import Path

import streamlit as st


# ==================================================
# 1. PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

LOGO_PATH = (
    PROJECT_ROOT
    / "app"
    / "assets"
    / "streamlitlogo.png"
)


# ==================================================
# 2. APPLICATION NAVIGATION
# ==================================================

PAGES = [
    {
        "label": "Home",
        "path": "Home.py",
        "icon": ":material/home:",
        "section": "OVERVIEW",
    },
    {
        "label": "Review Explorer",
        "path": "pages/1_Review_Explorer.py",
        "icon": ":material/search:",
        "section": "ANALYTICS",
    },
    {
        "label": "Sentiment Dashboard",
        "path": "pages/2_Sentiment_Dashboard.py",
        "icon": ":material/forum:",
        "section": "ANALYTICS",
    },
    {
        "label": "Category Dashboard",
        "path": "pages/3_Category_Dashboard.py",
        "icon": ":material/category:",
        "section": "ANALYTICS",
    },
    {
        "label": "App Comparison",
        "path": "pages/4_App_Comparison.py",
        "icon": ":material/compare_arrows:",
        "section": "ANALYTICS",
    },
    {
        "label": "Single Review Classifier",
        "path": "pages/5_Single_Review_Classifier.py",
        "icon": ":material/edit_note:",
        "section": "CLASSIFICATION",
    },
    {
        "label": "CSV Upload",
        "path": "pages/6_CSV_Upload.py",
        "icon": ":material/upload_file:",
        "section": "CLASSIFICATION",
    },
    {
        "label": "Model Information",
        "path": "pages/7_Model_Information.py",
        "icon": ":material/psychology:",
        "section": "MODEL",
    },
]


# ==================================================
# 3. GLOBAL APPLICATION STYLING
# ==================================================

def apply_app_style():
    """
    Apply consistent styling across all application pages.
    """

    st.markdown(
        """
        <style>

        /* ==========================================
           GLOBAL APPLICATION
        ========================================== */

        :root {
            --sauti-navy: #0B2F59;
            --sauti-teal: #08B99C;
            --sauti-cyan: #16B8C8;
            --sauti-text: #334155;
            --sauti-muted: #718096;
            --sauti-border: #E5EAF0;
            --sauti-background: #F3F7FB;
        }

        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1450px;
        }

        h1, h2, h3 {
            color: var(--sauti-navy);
        }


        /* ==========================================
           DEFAULT STREAMLIT NAVIGATION
        ========================================== */

        [data-testid="stSidebarNav"] {
            display: none !important;
        }


        /* ==========================================
           SIDEBAR BACKGROUND
        ========================================== */

        section[data-testid="stSidebar"] {
            background: #F7F9FC !important;
            border-right: 1px solid var(--sauti-border);
        }

        /* Remove unnecessary sidebar header height
           while retaining the collapse button. */

        section[data-testid="stSidebar"]
        [data-testid="stSidebarHeader"] {
            height: 2.35rem !important;
            min-height: 2.35rem !important;
            padding: 0 0.75rem !important;
            margin: 0 !important;
        }

        section[data-testid="stSidebar"]
        [data-testid="stSidebarHeader"] button {
            margin: 0 !important;
            padding: 0.2rem !important;
        }

        /* Remove top padding from sidebar content. */

        section[data-testid="stSidebar"]
        [data-testid="stSidebarContent"] {
            padding-top: 0 !important;
            margin-top: 0 !important;
        }

        section[data-testid="stSidebar"]
        [data-testid="stSidebarUserContent"] {
            padding-top: 0 !important;
            margin-top: 0 !important;
        }

        section[data-testid="stSidebar"] .block-container {
            padding-top: 0 !important;
            padding-bottom: 1rem !important;
        }


        /* ==========================================
           SIDEBAR VERTICAL SPACING
        ========================================== */

        section[data-testid="stSidebar"]
        [data-testid="stVerticalBlock"] {
            gap: 0.3rem !important;
        }


        /* ==========================================
           SIDEBAR BRANDING
        ========================================== */

        .sidebar-brand {
            color: var(--sauti-navy);
            font-size: 1.12rem;
            font-weight: 800;
            letter-spacing: -0.4px;
            line-height: 1.2;
            white-space: nowrap;
        }

        .sidebar-subtitle {
            color: var(--sauti-muted);
            font-size: 0.70rem;
            line-height: 1.4;
            margin-top: 4px;
            white-space: nowrap;
        }

        .sidebar-divider {
            border: none;
            border-top: 1px solid var(--sauti-border);
            margin: 0.55rem 0 0.65rem 0;
        }


        /* ==========================================
           SIDEBAR SECTION HEADINGS
        ========================================== */

        .sidebar-section {
            color: #8795A7;
            font-size: 0.66rem;
            font-weight: 750;
            letter-spacing: 0.11em;
            padding: 0 0.65rem;
            margin-top: 0.9rem;
            margin-bottom: 0.25rem;
        }


        /* ==========================================
           NAVIGATION LINKS
        ========================================== */

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"] {
            margin: 0 !important;
            padding: 0 !important;
        }

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"] a {
            display: flex !important;
            align-items: center !important;
            min-height: 41px !important;
            padding: 0.45rem 0.65rem !important;
            margin: 0 !important;
            border-radius: 8px !important;
            border-left: 3px solid transparent !important;

            color: var(--sauti-text) !important;
            font-size: 0.86rem !important;
            font-weight: 500 !important;

            background: transparent !important;

            transition:
                background-color 0.18s ease,
                color 0.18s ease;
        }

        /* Monochrome navigation icons. */

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"]
        [data-testid="stIconMaterial"] {
            color: #64748B !important;
            font-size: 1.15rem !important;
        }

        /* Hover state. */

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"] a:hover {
            background: #EAF0F6 !important;
            color: var(--sauti-navy) !important;
        }

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"] a:hover
        [data-testid="stIconMaterial"] {
            color: var(--sauti-navy) !important;
        }

        /* Active page. */

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"]
        a[aria-current="page"] {
            background: #E5F7F2 !important;
            color: #087D68 !important;
            border-left: 3px solid var(--sauti-teal) !important;
            font-weight: 700 !important;
        }

        section[data-testid="stSidebar"]
        [data-testid="stPageLink"]
        a[aria-current="page"]
        [data-testid="stIconMaterial"] {
            color: #087D68 !important;
        }


        /* ==========================================
           SIDEBAR DIVIDERS
        ========================================== */

        section[data-testid="stSidebar"] hr {
            border-color: var(--sauti-border);
        }


        /* ==========================================
           REUSABLE METRIC CARDS
        ========================================== */

        .metric-card {
            background: #FFFFFF;
            border: 1px solid var(--sauti-border);
            border-radius: 13px;
            padding: 1rem 1.1rem;
            min-height: 112px;
        }

        .metric-label {
            color: #64748B;
            font-size: 0.82rem;
            font-weight: 600;
        }

        .metric-value {
            color: var(--sauti-navy);
            font-size: 1.8rem;
            font-weight: 750;
            margin-top: 0.25rem;
        }

        .metric-help {
            color: #8492A6;
            font-size: 0.72rem;
            margin-top: 0.2rem;
        }


        /* ==========================================
           RESPONSIVE ADJUSTMENTS
        ========================================== */

        @media (max-width: 768px) {

            .block-container {
                padding-top: 1rem;
                padding-bottom: 1.5rem;
            }

            .sidebar-brand {
                font-size: 1rem;
            }

            .sidebar-subtitle {
                font-size: 0.66rem;
            }

            section[data-testid="stSidebar"]
            [data-testid="stPageLink"] a {
                min-height: 39px !important;
                font-size: 0.82rem !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# ==================================================
# 4. SIDEBAR BRANDING
# ==================================================

def render_sidebar_branding():
    """
    Render compact application branding.
    """

    logo_col, brand_col = st.columns(
        [0.24, 0.76],
        vertical_alignment="center",
        gap="small",
    )

    with logo_col:

        if LOGO_PATH.exists():

            st.image(
                str(LOGO_PATH),
                width=43,
            )

        else:

            st.markdown("🎙️")

    with brand_col:

        st.html(
            """
            <div class="sidebar-brand">
                Sauti Insights
            </div>

            <div class="sidebar-subtitle">
                Customer Voice Intelligence
            </div>
            """
        )


# ==================================================
# 5. SIDEBAR NAVIGATION
# ==================================================

def render_sidebar():
    """
    Render compact, grouped application navigation.
    """

    with st.sidebar:

        # ------------------------------------------
        # BRANDING
        # ------------------------------------------

        render_sidebar_branding()

        st.html(
            '<hr class="sidebar-divider">'
        )


        # ------------------------------------------
        # HOME
        # ------------------------------------------

        home_page = next(
            page
            for page in PAGES
            if page["section"] == "OVERVIEW"
        )

        st.page_link(
            home_page["path"],
            label=home_page["label"],
            icon=home_page["icon"],
            use_container_width=True,
        )


        # ------------------------------------------
        # GROUPED NAVIGATION
        # ------------------------------------------

        sections = [
            "ANALYTICS",
            "CLASSIFICATION",
            "MODEL",
        ]

        for section in sections:

            section_pages = [
                page
                for page in PAGES
                if page["section"] == section
            ]

            if not section_pages:
                continue

            st.html(
                f"""
                <div class="sidebar-section">
                    {section}
                </div>
                """
            )

            for page in section_pages:

                st.page_link(
                    page["path"],
                    label=page["label"],
                    icon=page["icon"],
                    use_container_width=True,
                )


# ==================================================
# 6. REUSABLE KPI METRIC CARD
# ==================================================

def render_metric_card(
    column,
    label,
    value,
    help_text="",
):
    """
    Render a reusable KPI card.
    """

    with column.container(border=True):

        st.markdown(f"**{label}**")

        st.markdown(
            f"""
            <h2 style="
                color: #0B2F59;
                font-size: 1.9rem;
                font-weight: 750;
                margin: 0.4rem 0;
            ">
                {value}
            </h2>
            """,
            unsafe_allow_html=True,
        )

        if help_text:
            st.caption(help_text)


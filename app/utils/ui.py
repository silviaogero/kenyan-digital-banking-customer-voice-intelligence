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



        /* ==========================================
           THEME-AWARE COLOUR SYSTEM
           Supports Streamlit light and dark themes.
        ========================================== */

        :root {
            color-scheme: light;
            --sauti-navy: #0B2F59;
            --sauti-teal: #08B99C;
            --sauti-cyan: #16B8C8;
            --sauti-text: #334155;
            --sauti-muted: #718096;
            --sauti-border: #E5EAF0;
            --sauti-background: #F3F7FB;
            --sauti-sidebar: #F7F9FC;
            --sauti-card: #FFFFFF;
            --sauti-hover: #EAF0F6;
            --sauti-active-bg: #E5F7F2;
            --sauti-active-text: #087D68;
            --sauti-icon: #64748B;
            --sauti-heading: #0B2F59;
        }

        html[data-theme="dark"],
        [data-theme="dark"] {
            color-scheme: dark;
            --sauti-navy: #DCEBFA;
            --sauti-teal: #35D6B5;
            --sauti-cyan: #48D4E0;
            --sauti-text: #E5EDF5;
            --sauti-muted: #B0BECC;
            --sauti-border: #354454;
            --sauti-background: #111820;
            --sauti-sidebar: #18232E;
            --sauti-card: #202D39;
            --sauti-hover: #2B3A48;
            --sauti-active-bg: #173D3A;
            --sauti-active-text: #72E2C8;
            --sauti-icon: #B8C7D6;
            --sauti-heading: #E5F0FA;
        }

        /* Main page and headings */
        .stApp {
            background-color: var(--sauti-background);
            color: var(--sauti-text);
        }

        .stApp,
        .stApp p,
        .stApp label,
        .stApp [data-testid="stMarkdownContainer"],
        .stApp [data-testid="stCaptionContainer"] {
            color: var(--sauti-text);
        }

        h1, h2, h3, h4, h5, h6 {
            color: var(--sauti-heading) !important;
        }

        /* Sidebar surfaces and branding */
        section[data-testid="stSidebar"] {
            background: var(--sauti-sidebar) !important;
            border-right: 1px solid var(--sauti-border) !important;
        }

        .sidebar-brand {
            color: var(--sauti-heading) !important;
        }

        .sidebar-subtitle {
            color: var(--sauti-muted) !important;
        }

        .sidebar-divider,
        section[data-testid="stSidebar"] hr {
            border-color: var(--sauti-border) !important;
        }

        .sidebar-section {
            color: var(--sauti-muted) !important;
        }

        /* Navigation links, icons, hover and active states */
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a {
            color: var(--sauti-text) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stPageLink"]
        [data-testid="stIconMaterial"] {
            color: var(--sauti-icon) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {
            background: var(--sauti-hover) !important;
            color: var(--sauti-heading) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover
        [data-testid="stIconMaterial"] {
            color: var(--sauti-heading) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stPageLink"]
        a[aria-current="page"] {
            background: var(--sauti-active-bg) !important;
            color: var(--sauti-active-text) !important;
            border-left-color: var(--sauti-teal) !important;
        }

        section[data-testid="stSidebar"] [data-testid="stPageLink"]
        a[aria-current="page"] [data-testid="stIconMaterial"] {
            color: var(--sauti-active-text) !important;
        }

        /* Reusable metric cards */
        .metric-card,
        [data-testid="stMetric"],
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-color: var(--sauti-border);
        }

        .metric-card {
            background: var(--sauti-card) !important;
            border-color: var(--sauti-border) !important;
        }

        .metric-label {
            color: var(--sauti-muted) !important;
        }

        .metric-value {
            color: var(--sauti-heading) !important;
        }

        .metric-help {
            color: var(--sauti-muted) !important;
        }

        /* Common Streamlit surfaces */
        [data-testid="stDataFrame"],
        [data-testid="stTable"],
        [data-testid="stFileUploader"],
        [data-testid="stAlert"] {
            border-color: var(--sauti-border);
        }

        [data-testid="stFileUploader"] section {
            background: var(--sauti-card);
            border-color: var(--sauti-border);
        }

        /* Form controls */
        .stTextInput input,
        .stTextArea textarea,
        .stNumberInput input,
        .stDateInput input,
        .stSelectbox [data-baseweb="select"] > div,
        .stMultiSelect [data-baseweb="select"] > div {
            background-color: var(--sauti-card) !important;
            color: var(--sauti-text) !important;
            border-color: var(--sauti-border) !important;
        }

        /* Buttons retain the Streamlit primary colour while improving contrast */
        .stButton button,
        .stDownloadButton button {
            border-color: var(--sauti-border);
        }

        /* Muted helper text remains readable in both themes */
        [data-testid="stHelp"],
        [data-testid="stCaptionContainer"],
        .stMarkdown small {
            color: var(--sauti-muted) !important;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


    # Detect the currently selected Streamlit appearance. The value follows
    # the Light/Dark/System choice in the Streamlit app menu.
    try:
        active_theme = st.context.theme.type
    except Exception:
        active_theme = "light"

    dark_mode = active_theme == "dark"

    if dark_mode:
        theme = {
            "background": "#0E1722",
            "surface": "#172432",
            "surface_alt": "#1D2D3C",
            "text": "#E8EFF6",
            "muted": "#B5C2CF",
            "border": "#344657",
            "primary": "#39D6B2",
            "hover": "#26394A",
            "active_bg": "#153B37",
            "active_text": "#8CEBD4",
            "soft_accent": "#183A3B",
            "soft_accent_text": "#A5F0DE",
        }
    else:
        theme = {
            "background": "#F3F7FB",
            "surface": "#FFFFFF",
            "surface_alt": "#F7F9FC",
            "text": "#334155",
            "muted": "#64748B",
            "border": "#E5EAF0",
            "primary": "#08B99C",
            "hover": "#EAF0F6",
            "active_bg": "#E5F7F2",
            "active_text": "#087D68",
            "soft_accent": "#EAF7F5",
            "soft_accent_text": "#087F78",
        }

    st.markdown(
        f"""
        <style>
        /* Runtime palette: selected from st.context.theme.type */
        .stApp {{
            background: {theme["background"]} !important;
            color: {theme["text"]} !important;
        }}

        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            background: {theme["background"]} !important;
            color: {theme["text"]} !important;
        }}

        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li,
        .stApp [data-testid="stCaptionContainer"],
        .stApp label,
        .stApp [data-testid="stMetricLabel"],
        .stApp [data-testid="stMetricValue"] {{
            color: {theme["text"]} !important;
        }}

        .stApp h1, .stApp h2, .stApp h3, .stApp h4,
        .stApp h5, .stApp h6 {{
            color: {theme["text"]} !important;
        }}

        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] > div {{
            background: {theme["surface_alt"]} !important;
            color: {theme["text"]} !important;
            border-color: {theme["border"]} !important;
        }}

        section[data-testid="stSidebar"] .block-container,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a,
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a span,
        section[data-testid="stSidebar"] [data-testid="stPageLink"] p {{
            color: {theme["text"]} !important;
        }}

        .sidebar-brand,
        .sidebar-section,
        .sidebar-subtitle {{
            color: {theme["text"]} !important;
        }}

        .sidebar-subtitle,
        .sidebar-section {{
            color: {theme["muted"]} !important;
        }}

        .sidebar-divider,
        section[data-testid="stSidebar"] hr {{
            border-color: {theme["border"]} !important;
        }}

        section[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover {{
            background: {theme["hover"]} !important;
            color: {theme["text"]} !important;
        }}

        section[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"],
        section[data-testid="stSidebar"] [data-testid="stPageLink"] a[aria-current="page"]:hover {{
            background: {theme["active_bg"]} !important;
            color: {theme["active_text"]} !important;
            border-left: 4px solid {theme["primary"]} !important;
            font-weight: 800 !important;
            box-shadow: inset 0 0 0 1px {theme["border"]};
        }}

        section[data-testid="stSidebar"] [data-testid="stPageLink"]
        a[aria-current="page"] span,
        section[data-testid="stSidebar"] [data-testid="stPageLink"]
        a[aria-current="page"] p,
        section[data-testid="stSidebar"] [data-testid="stPageLink"]
        a[aria-current="page"] [data-testid="stIconMaterial"] {{
            color: {theme["active_text"]} !important;
            font-weight: 800 !important;
        }}

        section[data-testid="stSidebar"] [data-testid="stPageLink"] a:not([aria-current="page"]) {{
            opacity: 0.92;
        }}


        /* Active item in Streamlit's built-in multipage sidebar navigation.
           Streamlit 1.67 uses stSidebarNavLink (not stPageLink) here. */
        div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"],
        div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"]:hover {{
            background: #153B37 !important;
            color: #8CEBD4 !important;
            border-left: 4px solid #39D6B2 !important;
            border-radius: 8px !important;
            font-weight: 800 !important;
            box-shadow: inset 0 0 0 1px #344657 !important;
        }}

        div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"] span,
        div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"] p,
        div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] {{
            color: #8CEBD4 !important;
            font-weight: 800 !important;
        }}

        /* Light theme equivalent, so the selected item remains distinct there too. */
        html:not([data-theme="dark"]) div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"],
        html:not([data-theme="dark"]) div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"]:hover {{
            background: #E5F7F2 !important;
            color: #087D68 !important;
            border-left: 4px solid #08B99C !important;
        }}

        html:not([data-theme="dark"]) div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"] span,
        html:not([data-theme="dark"]) div[data-testid="stSidebarNav"]
        ul[data-testid="stSidebarNavItems"]
        li a[data-testid="stSidebarNavLink"][aria-current="page"] [data-testid="stIconMaterial"] {{
            color: #087D68 !important;
        }}

        /* Page-specific custom HTML cards used across all seven pages */
        .stApp .section-heading, .stApp .snapshot-value, .stApp .capability-title,
        .stApp .workflow-title, .stApp .closing-title, .stApp .insight-title,
        .stApp .info-panel-title, .stApp .pipeline-heading, .stApp .signature-value,
        .stApp .upload-subheading, .stApp h1, .stApp h2, .stApp h3,
        .stApp h4, .stApp h5, .stApp h6 {{
            color: {theme["text"]} !important;
        }}

        .section-description, .snapshot-label, .capability-description,
        .workflow-description, .workflow-copy, .closing-description,
        .insight-description, .info-panel-text, .page-description,
        .results-count, .workflow-note, .signature-label,
        .pipeline-copy, .doc-note, .model-footer {{
            color: {theme["muted"]} !important;
        }}

        .section-kicker, .page-eyebrow, .workflow-number,
        .pipeline-index {{
            color: {theme["primary"]} !important;
        }}

        .snapshot-card, .capability-row, .workflow-step,
        .insight-card, .info-panel, .model-signature,
        .pipeline-step, .workflow-note {{
            background: {theme["surface"]} !important;
            color: {theme["text"]} !important;
            border-color: {theme["border"]} !important;
        }}

        .workflow-number {{
            background: {theme["soft_accent"]} !important;
            color: {theme["soft_accent_text"]} !important;
        }}

        .capability-icon {{
            background: {theme["soft_accent"]} !important;
            color: {theme["soft_accent_text"]} !important;
        }}

        .results-count, .app-chip {{
            background: {theme["soft_accent"]} !important;
            color: {theme["soft_accent_text"]} !important;
            border-color: {theme["border"]} !important;
        }}

        .closing-panel {{
            background: {theme["soft_accent"]} !important;
            border-color: {theme["border"]} !important;
        }}

        .home-footer, .model-footer {{
            color: {theme["muted"]} !important;
            border-color: {theme["border"]} !important;
        }}

        /* Streamlit widgets, controls and bordered containers */
        [data-testid="stMetric"],
        [data-testid="stVerticalBlockBorderWrapper"],
        [data-testid="stExpander"],
        [data-testid="stFileUploader"],
        [data-testid="stAlert"] {{
            border-color: {theme["border"]} !important;
        }}

        [data-testid="stFileUploader"] section {{
            background: {theme["surface"]} !important;
            border-color: {theme["border"]} !important;
        }}

        .stTextInput input, .stTextArea textarea,
        .stNumberInput input, .stDateInput input,
        [data-baseweb="select"] > div {{
            background: {theme["surface"]} !important;
            color: {theme["text"]} !important;
            border-color: {theme["border"]} !important;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            border-color: {theme["border"]} !important;
        }}

        .stTabs [data-baseweb="tab"] {{
            color: {theme["muted"]} !important;
        }}

        .stTabs [aria-selected="true"] {{
            color: {theme["primary"]} !important;
        }}

        .stTabs [data-baseweb="tab-highlight"] {{
            background: {theme["primary"]} !important;
        }}


        /* Improve low-contrast helper/caption text in dashboard pages */
        .stApp [data-testid="stCaptionContainer"],
        .stApp [data-testid="stCaptionContainer"] *,
        .stApp [data-testid="stHelp"],
        .stApp [data-testid="stHelp"] *,
        .stApp small,
        .stApp .stMarkdown small {{
            color: {theme["muted"]} !important;
        }}

        /* Multiselect selected-value chips and dropdown surfaces */
        .stApp [data-baseweb="select"] > div,
        .stApp [data-baseweb="popover"],
        .stApp [data-baseweb="menu"] {{
            background-color: {theme["surface"]} !important;
            color: {theme["text"]} !important;
            border-color: {theme["border"]} !important;
        }}

        .stApp [data-baseweb="tag"] {{
            background-color: {theme["active_bg"]} !important;
            color: {theme["active_text"]} !important;
            border: 1px solid {theme["primary"]} !important;
        }}

        .stApp [data-baseweb="tag"] *,
        .stApp [data-baseweb="tag"] svg {{
            color: {theme["active_text"]} !important;
            fill: {theme["active_text"]} !important;
        }}

        .stApp [data-baseweb="select"] input {{
            color: {theme["text"]} !important;
        }}

        /* Date range picker and calendar surfaces */
        .stApp [data-baseweb="datepicker"],
        .stApp [data-baseweb="calendar"],
        .stApp [data-baseweb="calendar"] * {{
            color: {theme["text"]} !important;
        }}

        .stApp [data-baseweb="datepicker"] input {{
            background-color: {theme["surface"]} !important;
            color: {theme["text"]} !important;
            border-color: {theme["border"]} !important;
        }}

        /* Keep dark blue/teal branded headers intact in either theme */
        .home-hero, .page-header {{
            color: #FFFFFF !important;
        }}
        .home-hero .hero-title, .home-hero .hero-description,
        .home-hero .hero-eyebrow, .home-hero .hero-tagline,
        .page-header .page-title, .page-header .page-description,
        .page-header .page-eyebrow {{
            color: #FFFFFF !important;
        }}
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
                color: var(--sauti-heading);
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



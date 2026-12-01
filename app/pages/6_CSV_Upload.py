from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import streamlit as st
from app.utils.ui import apply_app_style, render_sidebar

st.set_page_config(page_title="CSV Upload | Sauti Insights", page_icon="📤", layout="wide")
apply_app_style()
render_sidebar()
st.title("Bulk Review Classification")
st.info("CSV validation, batch predictions and downloadable results will be implemented in Commits 8 and 9.")

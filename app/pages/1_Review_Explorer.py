from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import streamlit as st
from app.utils.ui import apply_app_style, render_sidebar

st.set_page_config(page_title="Review Explorer | Sauti Insights", page_icon="🔎", layout="wide")
apply_app_style()
render_sidebar()
st.title("Review Explorer")
st.info("Historical review search and filters will be implemented in Commit 3.")

from pathlib import Path
import sys
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
import streamlit as st
from app.utils.ui import apply_app_style, render_sidebar

st.set_page_config(page_title="App Comparison | Sauti Insights", page_icon="📱", layout="wide")
apply_app_style()
render_sidebar()
st.title("Application Comparison")
st.info("Fair comparison of Equity Mobile, KCB Mobile and MCo-opCash Retail will be implemented in Commit 6.")

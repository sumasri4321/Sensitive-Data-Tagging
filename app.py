# app.py
import streamlit as st
from pages import login_page, dashboard

st.set_page_config(page_title="Sensitive Data Tagging", layout="wide")

# --- Session defaults ---
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False

# --- Routing ---
if st.session_state["authenticated"]:
    dashboard.show()
else:
    login_page.show()

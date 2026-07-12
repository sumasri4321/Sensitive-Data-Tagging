# pages/login_page.py
import streamlit as st
from utils.styles import load_background, login_css
from utils.auth import authenticate_user


def show():
    load_background("images/BG.gif")
    st.markdown(login_css(), unsafe_allow_html=True)

    if "show_login" not in st.session_state:
        st.session_state["show_login"] = False

    left, right = st.columns([9, 1])
    with left:
        st.markdown("<h2>Sensitive Data Tagging</h2>", unsafe_allow_html=True)
    with right:
        if st.button("Log In", key="open_visible"):
            st.session_state["show_login"] = True
            st.rerun()

    if st.session_state["show_login"] and not st.session_state.get("authenticated", False):
        st.markdown('<div class="modal-overlay"></div>', unsafe_allow_html=True)

        with st.form("db_admin_login_form", clear_on_submit=False):
            st.markdown("<h2>Log In</h2>", unsafe_allow_html=True)
            username = st.text_input("Email / Username", key="username_input")
            password = st.text_input("Password", type="password", key="password_input")

            c1, c2 = st.columns([1, 1])
            with c1:
                submit = st.form_submit_button("Log In")
            with c2:
                cancel = st.form_submit_button("Cancel")

            if cancel:
                st.session_state["show_login"] = False
                st.rerun()

            if submit:
                if authenticate_user(username, password):
                    st.success("✅ Login successful! Redirecting...")
                    st.session_state["authenticated"] = True
                    st.session_state["show_login"] = False
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password")

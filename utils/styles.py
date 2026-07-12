# utils/styles.py
import streamlit as st
import base64
import os

def load_background(image_path: str):
    """Load and set background image if available."""
    if os.path.exists(image_path):
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        css = f"""
        <style>
        [data-testid="stAppViewContainer"] {{
            background-image: url("data:image/png;base64,{b64}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}
        </style>
        """
        st.markdown(css, unsafe_allow_html=True)

def login_css():
    """Return CSS for login modal/button styling."""
    return """
    <style>
    .modal-overlay {
        position: relative;
        inset: 0;
        background: rgba(8,12,30,0.24);
        backdrop-filter: blur(6px);
        z-index: 998;
    }
    .stForm , .stForm st-emotion-cache-1bcyifm emjbblw1 {
        position: fixed !important;
        top: 60% !important;
        left: 50% !important;
        transform: translate(-50%, -50%) !important;
        z-index: 1001 !important;
        width: 520px !important;   /* fixed width */
        height: 520px !important;  /* auto height */
        max-width: 90%;            /* responsive for small screens */
        border-radius: 18px !important;  /* rounded corners */
        padding: 30px 26px !important;   /* more compact padding */
        box-shadow: 0 12px 40px rgba(0,0,0,0.15) !important;
        background: #fffffffa !important; /* slight transparency */
    }
    .stForm h2 {
        margin: 0 0 18px 0;
        text-align: center;
        color: #1f2b57;
        font-weight: 600;
    }
    .stTextInput>div>div>input {
        border-radius: 10px !important;
        height: 44px !important;
        font-size: 15px !important;
    }
    .stButton>button {
        border-radius: 10px !important;
        padding: 10px 20px !important;
        background: #2563eb !important;
        font-weight: 600 !important;
        color: #ffffff !important;
        border: none !important;
        transition: background 0.2s;
    }
    .stButton>button:hover {
        background: #1d4ed8 !important;
    }
    
    </style>
    """

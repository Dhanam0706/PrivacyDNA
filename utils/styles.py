import streamlit as st

def apply_terminal_theme(theme="Light"):
    """Restores the 'nice' layout with forced high-contrast visibility."""
    if theme == "Dark":
        bg, card, text, border = "#0f172a", "#1e293b", "#ffffff", "#334155"
    else:
        bg, card, text, border = "#f8fafc", "#ffffff", "#0f172a", "#e2e8f0"

    st.markdown(f"""
        <style>
        /* Global & Sidebar Background */
        .stApp, [data-testid="stSidebar"], [data-testid="stSidebarNav"] {{
            background-color: {bg} !important;
            color: {text} !important;
        }}

        /* Header Alignment */
        h1 {{ 
            color: {text} !important; 
            padding-top: 2rem !important; 
            font-weight: 800 !important;
        }}

        /* FIX VISIBILITY: File names, Browse button text, and Labels */
        [data-testid="stFileUploadDropzone"] p, 
        [data-testid="stFileUploadDropzone"] div,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stWidgetLabel"] p,
        .stTable td, .stTable th,
        label p {{
            color: {text} !important;
            opacity: 1 !important;
            -webkit-text-fill-color: {text} !important;
        }}

        /* Rectangle Box Styling */
        [data-testid="stFileUploadDropzone"] {{
            background-color: {card} !important;
            border: 2px dashed {border} !important;
        }}

        /* Buttons: Process & Download */
        .stButton > button, [data-testid="stBaseButton-secondary"] {{
            background: linear-gradient(90deg, #4f46e5, #06b6d4) !important;
            color: #ffffff !important;
            border: 1px solid #ffffff44 !important;
            font-weight: 700 !important;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3) !important;
        }}

        /* Risk Score Overlay */
        .risk-overlay {{
            text-align: center; font-weight: 800; font-size: 2.8rem;
            margin-top: -145px; color: {text} !important; padding-bottom: 90px;
        }}
        </style>
    """, unsafe_allow_html=True)
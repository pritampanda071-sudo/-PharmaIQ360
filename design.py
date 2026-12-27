import streamlit as st

def apply_design():
    st.markdown("""
    <style>

    .stApp {
        background: linear-gradient(
            135deg, #F8FBFF, #E7F1FC
        );
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg, #071D36, #123C60
        );
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] label {
        padding: 7px;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] label:hover {
        background-color: #24577D;
    }

    [data-testid="stMetric"] {
        background: white;
        border: 1px solid #D7E5F2;
        border-left: 5px solid #0284C7;
        padding: 20px;
        border-radius: 14px;
        box-shadow: 0 4px 15px #102A4310;
    }

    [data-testid="stMetricValue"] {
        color: #0369A1;
        font-weight: 700;
    }

    h1 {
        color: #0B2545 !important;
        font-weight: 800 !important;
    }

    h2, h3 {
        color: #164E78 !important;
    }

    .stButton button,
    .stDownloadButton button,
    .stFormSubmitButton button {
        background: linear-gradient(
            90deg, #0369A1, #0284C7
        );
        color: white !important;
        border: none;
        border-radius: 9px;
        padding: 10px 22px;
        font-weight: 600;
    }

    .stButton button:hover,
    .stDownloadButton button:hover,
    .stFormSubmitButton button:hover {
        background: #075985;
        color: white !important;
    }

    [data-testid="stForm"] {
        background: white;
        padding: 25px;
        border-radius: 16px;
        border: 1px solid #D7E5F2;
        box-shadow: 0 4px 16px #102A4310;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #D7E5F2;
        border-radius: 10px;
        overflow: hidden;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .pharma-banner {
        background: linear-gradient(
            110deg, #071D36, #0369A1
        );
        padding: 30px;
        border-radius: 16px;
        margin-bottom: 25px;
        box-shadow: 0 5px 20px #102A4320;
    }

    .pharma-title {
        color: white;
        font-size: 36px;
        font-weight: 800;
    }

    .pharma-subtitle {
        color: #D5EAFE;
        font-size: 15px;
        margin-top: 8px;
    }

    .pharma-version {
        color: #BAE6FD;
        font-size: 12px;
        margin-top: 15px;
    }

    </style>
    """, unsafe_allow_html=True)


def brand_header():
    st.markdown("""
    <div class="pharma-banner">
        <div class="pharma-title">
            💊 PharmaIQ 360
        </div>
        <div class="pharma-subtitle">
            Integrated Pharmaceutical Quality
            &amp; Compliance Intelligence Platform
        </div>
        <div class="pharma-version">
            PROFESSIONAL EDITION |
            EDUCATIONAL PROTOTYPE
        </div>
    </div>
    """, unsafe_allow_html=True)


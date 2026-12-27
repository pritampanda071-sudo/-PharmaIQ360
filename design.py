import streamlit as st

def apply_design():
    st.markdown("""<style>
    .stApp {background:#F6F8FC;}
    header[data-testid="stHeader"] {background:rgba(246,248,252,.94);}
    .block-container {max-width:1430px;padding:2.2rem 2.5rem 4rem;}
    [data-testid="stSidebar"] {background:#102E49;}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] small {color:#F1F6FA!important;}
    [data-testid="stSidebar"] [role="radiogroup"] label {padding:6px 9px;border-radius:7px;}
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#224B65;}
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {color:#D0E2EE!important;}
    [data-testid="stSidebar"] button {border-color:#55748B;}
    [data-testid="stMetric"] {padding:18px 20px;background:white;border:1px solid #DCE5EF;border-left:4px solid #067C91;border-radius:12px;min-height:100px;}
    [data-testid="stMetricValue"] {color:#123C58;font-weight:700;}
    [data-testid="stMetricLabel"] p {color:#52677D;font-weight:600;}
    h1,h2,h3 {color:#102E49;letter-spacing:-.025em;}
    [data-testid="stForm"] {background:white;padding:24px;border:1px solid #DCE5EF;border-radius:14px;}
    [data-testid="stDataFrame"] {border:1px solid #DCE5EF;border-radius:10px;}
    .piq-header {display:flex;align-items:center;gap:16px;color:white;background:linear-gradient(110deg,#102E49,#075C70);padding:24px 28px;border-radius:16px;margin:0 0 14px;}
    .piq-mark {width:57px;height:57px;border-radius:14px;display:grid;place-items:center;background:#FFFFFF19;border:1px solid #FFFFFF45;font-size:19px;font-weight:800;letter-spacing:-1px;flex:none;color:#FFF;}
    .piq-name {font-size:29px;font-weight:800;line-height:1.15;letter-spacing:-.8px;color:#FFF;}
    .piq-tagline {color:#D9EDF2;font-size:14px;margin-top:6px;}
    .piq-edition {margin-left:auto;background:#FFFFFF17;border:1px solid #FFFFFF40;padding:7px 12px;border-radius:8px;color:#E1F4F6;font-size:12px;font-weight:600;white-space:nowrap;}
    .piq-footer {border-top:1px solid #DCE5EF;display:flex;justify-content:space-between;align-items:center;gap:14px;padding:18px 0 0;margin-top:30px;color:#536A7D;font-size:12px;flex-wrap:wrap;}
    .piq-footer strong {color:#102E49;font-size:14px;}
    .piq-footer a {color:#067C91;font-weight:650;text-decoration:none;margin-left:13px;}
    .piq-footer a:hover {text-decoration:underline;}
    .piq-legal {color:#536A7D;font-size:12px;line-height:1.6;margin-top:8px;}
    @media(max-width:650px) {
       .block-container {padding:1.3rem 1rem 3rem;}
       .piq-header {padding:18px;gap:11px;flex-wrap:wrap;}
       .piq-mark {width:45px;height:45px;font-size:16px;}
       .piq-name {font-size:24px;}
       .piq-tagline {font-size:12px;}
       .piq-edition {margin-left:0;}
       .piq-footer a {margin:0 12px 0 0;}
    }
    </style>""", unsafe_allow_html=True)

def brand_header():
    st.markdown("""<div class="piq-header"><div class="piq-mark">IQ</div>
    <div><div class="piq-name">PharmaIQ360</div><div class="piq-tagline">Pharmaceutical Quality Intelligence</div></div>
    <div class="piq-edition">Portfolio edition 2.1</div></div>""", unsafe_allow_html=True)

def brand_footer():
    st.markdown("""<div class="piq-footer"><div><strong>Developed by Pritam Panda</strong><br>
    M.Pharm · Pharmaceutical Chemistry</div><div>© 2026 PharmaIQ360
    <a href="https://github.com/pritampanda071-sudo/-PharmaIQ360" target="_blank" rel="noopener noreferrer">GitHub</a>
    <a href="https://www.linkedin.com/in/pritam-panda-68166b3b2" target="_blank" rel="noopener noreferrer">LinkedIn</a></div></div>
    <div class="piq-legal">Educational demonstration with synthetic data only. Not a validated GxP system or a real batch-release tool.</div>""", unsafe_allow_html=True)

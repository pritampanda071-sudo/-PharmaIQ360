import streamlit as st

def apply_design():
    st.markdown("""<style>
    .stApp {background:radial-gradient(ellipse at 15% 15%,#342064 0%,transparent 48%),radial-gradient(ellipse at 85% 80%,#073c55 0%,transparent 50%),#0b1025;background-size:150% 150%;animation:aurora 18s ease infinite alternate;color:#f0f5ff;color-scheme:dark;}
    @keyframes aurora {from{background-position:0% 0%}to{background-position:100% 100%}}
    @keyframes rise {from{opacity:0;transform:translateY(9px)}to{opacity:1;transform:translateY(0)}}
    @keyframes glow {50%{box-shadow:0 0 24px #22d3ee55}}
    @keyframes drift {50%{transform:translateY(-9px) rotate(8deg)}}
    header[data-testid="stHeader"] {background:#0b1025dd;}
    .block-container {max-width:1430px;padding:2.2rem 2.5rem 4rem;}
    [data-testid="stSidebar"] {background:linear-gradient(160deg,#141936,#211744);border-right:1px solid #6552a4;}
    h1,h2,h3 {color:#f1f5ff!important;letter-spacing:-.025em;}
    [data-testid="stMarkdownContainer"] p,[data-testid="stWidgetLabel"] p {color:#e2e8ff;}
    [data-testid="stCaptionContainer"] {color:#b9c8e9!important;}
    [data-testid="stMetric"],[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stForm"] {background:linear-gradient(145deg,#24254bd9,#152a43d9);border:1px solid #6356a4;border-radius:16px;box-shadow:0 8px 28px #0003;animation:rise .45s ease both;transition:transform .2s,box-shadow .2s;}
    [data-testid="stMetric"] {padding:18px;border-left:4px solid #22d3ee;}
    [data-testid="stMetric"]:hover {transform:translateY(-3px);box-shadow:0 0 24px #22d3ee33;}
    [data-testid="stMetricValue"] {color:#67e8f9;font-weight:700;}
    [data-testid="stDataFrame"] {border:1px solid #6552a4;border-radius:10px;}
    .stButton button,.stDownloadButton button,.stFormSubmitButton button {background:linear-gradient(110deg,#22d3ee,#60a5fa)!important;color:#08162b!important;border:0!important;border-radius:12px;min-height:44px;font-weight:700;transition:transform .2s,box-shadow .2s;}
    .stButton button p,.stDownloadButton button p,.stFormSubmitButton button p {color:#08162b!important;}
    .stButton button:hover,.stDownloadButton button:hover {transform:translateY(-2px);box-shadow:0 0 22px #22d3ee88;}
    .piq-header {position:relative;overflow:hidden;display:flex;align-items:center;gap:16px;background:linear-gradient(110deg,#5424a6,#1746a2,#075c79);background-size:180% 180%;animation:aurora 12s ease infinite alternate;padding:24px 28px;border:1px solid #8b7cf1;border-radius:18px;margin-bottom:14px;}
    .piq-header:after {content:"";position:absolute;right:14%;top:8px;width:95px;height:95px;opacity:.22;pointer-events:none;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Cg stroke='%2367e8f9' stroke-width='2' fill='none'%3E%3Cpath d='M20 35L50 15 80 35 80 65 50 85 20 65Z M50 15L50 50 80 65 M20 65L50 50'/%3E%3C/g%3E%3Cg fill='%23a5f3fc'%3E%3Ccircle cx='20' cy='35' r='5'/%3E%3Ccircle cx='50' cy='15' r='5'/%3E%3Ccircle cx='80' cy='35' r='5'/%3E%3Ccircle cx='80' cy='65' r='5'/%3E%3Ccircle cx='50' cy='85' r='5'/%3E%3Ccircle cx='20' cy='65' r='5'/%3E%3Ccircle cx='50' cy='50' r='6'/%3E%3C/g%3E%3C/svg%3E") center/contain no-repeat;animation:drift 6s ease infinite;}
    .piq-mark {width:57px;height:57px;border-radius:14px;display:grid;place-items:center;background:#101c49;border:1px solid #67e8f9;font-size:19px;font-weight:800;flex:none;color:#a5f3fc;animation:glow 4s infinite;}
    .piq-name {font-size:29px;font-weight:800;color:#fff;line-height:1.15;}
    .piq-tagline {color:#dce9ff;font-size:14px;margin-top:6px;}
    .piq-edition {margin-left:auto;background:#101c49;border:1px solid #8b7cf1;padding:7px 12px;border-radius:8px;color:#a5f3fc;font-size:12px;white-space:nowrap;z-index:1;}
    .piq-footer {border-top:1px solid #6552a4;display:flex;justify-content:space-between;gap:14px;padding:18px 0 0;margin-top:30px;color:#c4d0ed;font-size:12px;flex-wrap:wrap;}
    .piq-footer strong {color:#67e8f9;font-size:14px;text-shadow:0 0 12px #22d3ee66;}
    .piq-footer a {color:#a5f3fc;font-weight:650;margin-left:13px;}
    .piq-legal {color:#b9c8e9;font-size:12px;line-height:1.6;margin-top:8px;}
    @media(max-width:650px){.block-container{padding:1.3rem 1rem 3rem;}.piq-header{padding:18px;gap:11px;flex-wrap:wrap;}.piq-mark{width:45px;height:45px;}.piq-name{font-size:24px;}.piq-edition{margin-left:0;}.piq-footer a{margin:0 12px 0 0;}}
    @media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;}}
    </style>""", unsafe_allow_html=True)

def brand_header():
    st.markdown("""<div class="piq-header"><div class="piq-mark">IQ</div>
    <div><div class="piq-name">PharmaIQ360</div><div class="piq-tagline">Pharmaceutical Quality Intelligence</div></div>
    <div class="piq-edition">Futuristic edition 4.0</div></div>""", unsafe_allow_html=True)

def brand_footer():
    st.markdown("""<div class="piq-footer"><div><strong>Developed by Pritam Panda</strong><br>
    M.Pharm · Pharmaceutical Chemistry</div><div>© 2026 PharmaIQ360
    <a href="https://github.com/pritampanda071-sudo/-PharmaIQ360" target="_blank" rel="noopener noreferrer">GitHub</a>
    <a href="https://www.linkedin.com/in/pritam-panda-68166b3b2" target="_blank" rel="noopener noreferrer">LinkedIn</a></div></div>
    <div class="piq-legal">Educational demonstration with synthetic data only. Not a validated GxP system or a real batch-release tool.</div>""", unsafe_allow_html=True)

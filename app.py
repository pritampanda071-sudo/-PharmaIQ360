import time
import streamlit as st
from design import apply_design
import v2_core as core
import v2_ui as ui

st.set_page_config(page_title='PharmaIQ 360 | Professional',page_icon='🔬',layout='wide')
apply_design()
st.markdown('''<style>
.block-container{max-width:1480px;padding-top:2.2rem}
[data-testid="stMetric"]{min-height:108px;border-left:3px solid #0ea5c6;box-shadow:0 4px 14px #153c6410}
[data-testid="stMetricLabel"]{font-weight:600}
.pharma-v2{background:linear-gradient(115deg,#0a2342 0%,#0a4265 72%,#0b8d99 100%);border-radius:18px;color:white;padding:24px 28px;margin-bottom:22px;box-shadow:0 8px 20px #173b631a}
.pharma-v2 strong{font-size:32px;letter-spacing:-1px}.pharma-v2 small{display:block;letter-spacing:.12em;color:#a8e6e8;font-size:11px;font-weight:bold;margin-bottom:8px}.pharma-v2 p{margin:7px 0 0;color:#e0f4fa;font-size:14px}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#d2e7f5!important}
</style><div class="pharma-v2"><small>PHARMACEUTICAL QUALITY INTELLIGENCE</small><strong>PharmaIQ 360</strong><p>Professional Edition 2.0 · Local educational prototype</p></div>''',unsafe_allow_html=True)
core.init()
if not core.users_exist():
    st.header('First-time demo account setup')
    st.caption('Create three different passwords of at least 10 characters. Do not reuse personal passwords. Keep this app on localhost.')
    with st.form('setup_v2',clear_on_submit=True):
        passwords={u:st.text_input(f'{role} ({u}) password',type='password') for u,role in core.ROLES.items()}
        submit=st.form_submit_button('Initialize demo accounts')
    if submit:
        try: core.setup(passwords); st.rerun()
        except ValueError as e: st.error(str(e))
    st.stop()
user=st.session_state.get('v2_user')
role=core.role(user) if user else None
if not role:
    st.header('Sign in to your workspace')
    with st.form('login_v2',clear_on_submit=True):
        username=st.text_input('Username',placeholder='qc / qa / admin')
        password=st.text_input('Password',type='password')
        submit=st.form_submit_button('Sign in')
    if submit:
        if time.monotonic()<st.session_state.get('login_retry',0): st.error('Wait a few seconds and try again.')
        else:
            logged=core.login(username,password)
            if logged:
                st.session_state['v2_user']=logged; st.rerun()
            else:
                st.session_state['login_retry']=time.monotonic()+2
                st.error('Incorrect username or password.')
    st.caption('Local demonstration only. No production security or electronic signature claim.')
    st.stop()

st.sidebar.title('Workspace')
st.sidebar.write(f'Signed in: **{user}** · {role}')
if st.sidebar.button('Sign out'):
    core.note(user,'Signed out','Local session'); st.session_state.clear(); st.rerun()
pages={'Dashboard':ui.dashboard,'Batch Registration':ui.register,'Smart LIMS':ui.lims,'OOS Investigation':ui.oos,'CAPA Management':ui.capa,'Risk Assessment':ui.risk,'QA Review':ui.qa_review,'Audit Trail':ui.audit,'Validation Centre':ui.validation,'Reports':ui.reports,'System Architecture':ui.architecture}
page=st.sidebar.radio('Navigation',list(pages),key='v2_page')
st.sidebar.divider(); st.sidebar.caption('Pritam Panda | M.Pharm'); st.sidebar.caption('Version 2.0 · Simulated data only')
pages[page](user,role)
st.caption('Educational proof of concept. No real batch disposition, GxP validation or regulatory compliance certification.')

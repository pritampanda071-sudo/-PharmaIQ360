import os
import tempfile
import time
from pathlib import Path
import streamlit as st

from database import set_workspace, reset_workspace
from design import apply_design, brand_header, brand_footer
import v2_core as core
import v2_ui as ui
import demo_workspace

st.set_page_config(page_title='PharmaIQ360 | Quality Intelligence', page_icon=str(Path(__file__).parent/'favicon.png') if (Path(__file__).parent/'favicon.png').exists() else '🧪', layout='wide', initial_sidebar_state='expanded')
apply_design()
brand_header()

# Public Render deployments are isolated portfolio sandboxes.
# Local password mode must never be selected on a public server.
public_demo = (os.getenv('PHARMAIQ_LOCAL_MODE') != '1' or bool(os.getenv('RENDER') or os.getenv('RENDER_SERVICE_ID')))

def show_workspace():
    core.init()
    if public_demo:
        st.caption('Interactive portfolio demo · Synthetic data · Your changes are isolated and temporary.')
        if 'v2_user' not in st.session_state:
            st.subheader('Explore a pharmaceutical quality workspace')
            st.write('Select a simulated role to explore the workflow. No account or personal data is required.')
            roles = [('qc','QC Analyst','Register demo batches, enter laboratory results and assess quality risks.'),
                     ('qa','QA Reviewer','Review investigations, CAPA and quality decisions.'),
                     ('admin','Admin','View records, run functional checks and export reports.')]
            for col,(key,label,description) in zip(st.columns(3),roles):
                with col:
                    with st.container(border=True):
                        st.markdown(f'**{label}**')
                        st.write(description)
                        if st.button(f'Explore {label}',key=f'demo_{key}',width="stretch"):
                            st.session_state['v2_user']=key
                            st.rerun()
            brand_footer()
            return
    elif not core.users_exist():
        st.header('Local account setup')
        st.caption('Local use only. Choose three different passwords, at least 10 characters. Never expose this local mode to the internet.')
        with st.form('setup_v2',clear_on_submit=True):
            passwords={u:st.text_input(f'{role} ({u}) password',type='password') for u,role in core.ROLES.items()}
            submit=st.form_submit_button('Initialize local accounts')
        if submit:
            try:
                core.setup(passwords)
                st.rerun()
            except ValueError as e:
                st.error(str(e))
        brand_footer()
        return
    user=st.session_state.get('v2_user')
    role=core.role(user) if user else None
    if not role:
        st.header('Sign in to your local workspace')
        with st.form('login_v2',clear_on_submit=True):
            username=st.text_input('Username',placeholder='qc / qa / admin')
            password=st.text_input('Password',type='password')
            submit=st.form_submit_button('Sign in')
        if submit:
            if time.monotonic()<st.session_state.get('login_retry',0):
                st.error('Wait a few seconds and try again.')
            else:
                logged=core.login(username,password)
                if logged:
                    st.session_state['v2_user']=logged
                    st.rerun()
                else:
                    st.session_state['login_retry']=time.monotonic()+2
                    st.error('Incorrect username or password.')
        brand_footer()
        return
    st.sidebar.title('Workspace')
    st.sidebar.write(f'**{role}** · '+('DEMO' if public_demo else user))
    if st.sidebar.button('Switch demo role' if public_demo else 'Sign out',width="stretch"):
        core.note(user,'Role exited','Demo session' if public_demo else 'Local session')
        for key in ('v2_user','v2_page','v2_tests','login_retry'):
            st.session_state.pop(key,None)
        st.rerun()
    pages={'Dashboard':ui.dashboard,'Batch Registration':ui.register,'Smart LIMS':ui.lims,
           'OOS Investigation':ui.oos,'CAPA Management':ui.capa,'Risk Assessment':ui.risk,
           'QA Review':ui.qa_review,'Audit Trail':ui.audit,'Validation Centre':ui.validation,
           'Reports':ui.reports,'System Architecture':ui.architecture}
    page=st.sidebar.radio('Navigation',list(pages),key='v2_page')
    st.sidebar.divider()
    if public_demo:
        st.sidebar.caption('Temporary per-session workspace. Never enter confidential or real company data.')
        if st.sidebar.button('Reset sample workspace',width="stretch"):
            old=st.session_state.pop('_demo_directory',None)
            st.session_state.clear()
            if old:
                old.cleanup()
            st.rerun()
    st.sidebar.caption('Developed by Pritam Panda')
    pages[page](user,role)
    brand_footer()

if public_demo:
    if '_demo_directory' not in st.session_state:
        st.session_state['_demo_directory']=tempfile.TemporaryDirectory(prefix='pharmaiq_demo_')
    token=set_workspace(Path(st.session_state['_demo_directory'].name)/'demo.sqlite3')
    try:
        demo_workspace.seed()
        show_workspace()
    finally:
        reset_workspace(token)
else:
    show_workspace()

"""Streamlit screens for the PharmaIQ 360 demo."""
from contextlib import closing
from datetime import date, datetime, timezone
from io import BytesIO
from xml.sax.saxutils import escape
import pandas as pd
import streamlit as st
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from database import connect
from quality import SPECIFICATIONS
from qms import calculate_risk
import v2_core as core


def read(table):
    if table not in core.TABLES:
        raise ValueError('Invalid report table')
    with closing(connect()) as c:
        return pd.read_sql_query(f'SELECT * FROM {table}',c)

def table(df):
    if df.empty:
        st.info('No records yet.')
    else:
        st.dataframe(df, width="stretch", hide_index=True)

def run(action,*args,success='Saved successfully.'):
    try:
        result=action(*args)
    except (ValueError,PermissionError) as e:
        st.error(str(e))
        return False,None
    st.success(success)
    return True,result

def batch_choice(label='Select batch'):
    ids=read('batches')['batch_id'].tolist()
    if not ids:
        st.info('Register a batch first using the QC Analyst role.')
        return None
    return st.selectbox(label,ids)

def dashboard(user,role):
    st.header('Quality intelligence')
    b,r,i,cap,risk=[read(t) for t in ('batches','qc_results','investigations','capa','risk_assessments')]
    st.caption('Live overview of recorded synthetic manufacturing and laboratory data.')
    selection=st.selectbox('Filter dashboard by batch',['All batches']+b.batch_id.tolist())
    if selection!='All batches':
        b=b[b.batch_id==selection]; r=r[r.batch_id==selection]; i=i[i.batch_id==selection]
        risk=risk[risk.batch_id==selection]; cap=cap[cap.investigation_id.isin(i.id)]
    alerts=int((r.status=='OOS').sum()); passed=int((r.status=='PASS').sum())
    cols=st.columns(4)
    for col,label,value in zip(cols,['Registered batches','QC results','Passed tests','OOS alerts'],[len(b),len(r),passed,alerts]):
        col.metric(label,value)
    cols=st.columns(3)
    cols[0].metric('Test alert rate',f'{alerts/len(r)*100:.1f}%' if len(r) else '—')
    cols[1].metric('Open CAPA',int((cap.status!='Closed').sum()))
    cols[2].metric('High risk records',int((risk.risk_level.str.lower()=='high').sum()))
    left,right=st.columns(2)
    with left:
        st.subheader('QC results by test')
        if not r.empty:
            chart=r.groupby(['test_name','status']).size().unstack(fill_value=0).reindex(columns=['PASS','OOS'],fill_value=0)
            st.bar_chart(chart,color=['#22D3EE','#FB7185'])
        else: st.info('No QC results.')
    with right:
        st.subheader('Risk distribution')
        if not risk.empty:
            chart=risk.risk_level.value_counts().reindex(['Low','Medium','High'],fill_value=0)
            st.bar_chart(chart,color='#A78BFA')
        else: st.info('No risk assessments.')
    st.subheader('Batch decision support')
    states=pd.DataFrame([{'Batch':x,**core.state(x)} for x in b.batch_id])
    table(states)
    if not states.empty and (states.status=='Hold / investigate').any():
        st.warning('Queue priority: investigate specification alerts and high-risk records. No automatic release decision is made.')
    st.subheader('QC result history')
    table(r)
    st.subheader('Registered batches'); table(b)

def register(user,role):
    st.header('Batch registration')
    if role=='QC Analyst':
        with st.form('register'):
            batch=st.text_input('Batch ID',placeholder='PCM-002')
            a,b=st.columns(2)
            a.text_input('Product',value='Paracetamol',disabled=True)
            b.text_input('Strength',value='500 mg',disabled=True)
            manufactured=st.date_input('Manufacturing date',max_value=date.today())
            submitted=st.form_submit_button('Register batch')
        if submitted: run(core.register,user,batch,manufactured)
    else: st.info('Read-only for this role. Switch to QC Analyst to register batches.')
    table(read('batches'))

def specification_label(k):
    lo,hi=SPECIFICATIONS[k]
    if hi is None: return f'≥ {lo}'
    if lo==0: return f'≤ {hi}'
    return f'{lo} – {hi}'

def lims(user,role):
    st.header('Smart LIMS')
    st.caption('Demo product-specific limits • simplified dissolution assessment • not compendial specifications')
    batch=batch_choice()
    if not batch: return
    existing=read('qc_results'); existing=existing[existing.batch_id==batch]
    if not existing.empty:
        st.info('Recorded results are retained. New submissions for this batch are disabled in v2.')
        table(existing)
    elif role=='QC Analyst':
        with st.form('qc_results'):
            vals={}; cols=st.columns(2)
            for n,k in enumerate(SPECIFICATIONS):
                vals[k]=cols[n%2].number_input(f'{k} | {specification_label(k)}',min_value=0.0,value=None,step=.1,format='%.2f')
            submit=st.form_submit_button('Analyze and save results')
        if submit:
            if any(v is None for v in vals.values()): st.error('Complete all six results.')
            else:
                ok,rows=run(core.save_qc,user,batch,vals)
                if ok:
                    table(pd.DataFrame(rows,columns=['Batch','Test','Result','Status']))
                    st.warning('QA review required. No batch release action is available.')
    else: st.info('QC Analyst role is required to enter laboratory results.')
    st.subheader('Demo specification register')
    table(pd.DataFrame([{'Test':k,'Limit':specification_label(k)} for k in SPECIFICATIONS]))

def oos(user,role):
    st.header('OOS investigation')
    r=read('qc_results'); r=r[r.status=='OOS']; inv=read('investigations')
    st.subheader('Outstanding specification alerts'); table(r)
    pending=r[~r.id.isin(inv.qc_result_id)]
    if role in ('QC Analyst','QA Reviewer') and not pending.empty:
        with st.form('new_oos'):
            ids=pending.id.tolist()
            target=st.selectbox('Result ID',ids)
            obs=st.text_area('Initial observation (do not assume the root cause)')
            submit=st.form_submit_button('Create investigation')
        if submit: run(core.create_investigation,user,target,obs)
    inv=read('investigations'); st.subheader('Investigation history'); table(inv)
    if role=='QA Reviewer' and not inv.empty:
        with st.form('findings'):
            idx=st.selectbox('Investigation ID',inv.id.tolist())
            evidence=st.text_area('Investigation evidence (synthetic only)')
            root=st.text_area('Documented root cause / conclusion')
            submit=st.form_submit_button('Record QA findings')
        if submit: run(core.review_investigation,user,idx,evidence,root)
    st.subheader('Findings history'); table(read('investigation_findings'))

def capa(user,role):
    st.header('CAPA management')
    st.caption('Corrective and preventive action planning, execution and effectiveness review.')
    inv=read('investigations'); findings=read('investigation_findings')
    qualified=inv[inv.id.isin(findings.investigation_id)]
    if role=='QA Reviewer' and not qualified.empty:
        with st.form('new_capa'):
            idx=st.selectbox('Investigation ID',qualified.id.tolist())
            corrective=st.text_area('Corrective action')
            preventive=st.text_area('Preventive action')
            owner=st.text_input('Responsible person')
            due=st.date_input('Target completion date',min_value=date.today())
            submit=st.form_submit_button('Create CAPA')
        if submit: run(core.create_capa,user,idx,corrective,preventive,owner,due)
    elif role=='QA Reviewer': st.info('Record investigation findings before creating a new CAPA.')
    df=read('capa'); table(df)
    transitions={'Open':'In progress','In progress':'Effectiveness review','Effectiveness review':'Closed'}
    open_rows=df[df.status.isin(transitions)]
    if role=='QA Reviewer' and not open_rows.empty:
        idx=st.selectbox('CAPA record to update',open_rows.id.tolist())
        old=open_rows.loc[open_rows.id==idx,'status'].iloc[0]; new=transitions[old]
        with st.form('capa_update'):
            st.write(f'{old} → {new}')
            evidence=st.text_area('Implementation / effectiveness evidence')
            submit=st.form_submit_button(f'Mark {new}')
        if submit: run(core.update_capa,user,idx,new,evidence)
    st.subheader('Status history'); table(read('capa_updates'))

def risk(user,role):
    st.header('Quality risk assessment')
    st.caption('FMEA demonstration • scores 1–5 • RPN = severity × occurrence × detection difficulty')
    batch=batch_choice()
    if batch and role in ('QC Analyst','QA Reviewer'):
        hazard=st.text_area('Failure mode / hazard')
        a,b,c=st.columns(3)
        s=a.slider('Severity',1,5,3); o=b.slider('Occurrence',1,5,3); d=c.slider('Detection difficulty',1,5,3)
        rpn,level=calculate_risk(s,o,d)
        a,b=st.columns(2); a.metric('RPN',rpn); b.metric('Demo level',level)
        if level=='High': st.warning('High demo RPN: prioritize review of the failure mode and document mitigation. Not an AI prediction.')
        if st.button('Save risk assessment'): run(core.save_risk,user,batch,hazard,s,o,d)
    st.subheader('Risk history'); table(read('risk_assessments'))
    st.caption('Demo thresholds: low <20; medium 20–59; high ≥60. No official universal RPN limits assumed.')

def qa_review(user,role):
    st.header('QA review & decision support')
    batch=batch_choice()
    if batch:
        state=core.state(batch)
        if state['status']=='Eligible for demo QA review': st.success(state['status'])
        else: st.warning(state['status'])
        a,b,c=st.columns(3); a.metric('QC results',state['test_count']); b.metric('OOS alerts',state['alerts']); c.metric('High risks',state['high_risks'])
        st.write(f"Pending investigations: {state['pending_investigations']} • Open CAPA: {state['open_capa']}")
        if state['incomplete']: st.info('Testing data are missing, duplicated or inconsistent. Reconcile without overwriting original records.')
        if role=='QA Reviewer':
            options=['Hold'] if state['status']!='Eligible for demo QA review' else ['Hold','Demo review recorded']
            with st.form('qa_review'):
                decision=st.selectbox('Review decision',options)
                reason=st.text_area('Documented rationale')
                submit=st.form_submit_button('Record QA review')
            if submit: run(core.review,user,batch,decision,reason)
        else: st.info('Only QA Reviewer can record decisions.')
    st.subheader('Historical QA review records'); table(read('qa_reviews').drop(columns=['snapshot'],errors='ignore'))
    st.info('This prototype does not release or reject real batches. An OOS or high-risk record stays on hold under conservative demo rules.')

def export_safe(df):
    # Avoid spreadsheet formula interpretation of user-entered strings.
    return df.map(lambda x: "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@','\t','\r')) else x) if hasattr(df,'map') else df.applymap(lambda x: "'"+x if isinstance(x,str) and x.lstrip().startswith(('=','+','-','@','\t','\r')) else x)

def audit(user,role):
    st.header('Activity log')
    df=read('audit_trail').sort_values('id',ascending=False)
    st.metric('Recorded events',len(df))
    query=st.text_input('Search activity')
    if query and not df.empty:
        df=df[df.astype(str).apply(lambda c:c.str.contains(query,case=False,regex=False)).any(axis=1)]
    table(df)
    if role in ('Admin','QA Reviewer'):
        if st.download_button('Download activity log',export_safe(df).to_csv(index=False).encode(),'PharmaIQ360_Audit.csv','text/csv'):
            core.note(user,'Audit export requested','Filtered activity log')
    st.warning('Prototype activity log; original v1 records are retained. Not tamper-proof, not a validated Part 11 audit trail.')

def verification_tests():
    tests=[]
    def check(req,name,expected,fn):
        try: actual=fn(); passed=actual==expected
        except Exception as e: actual=f'{type(e).__name__}: {e}'; passed=False
        tests.append({'Requirement':req,'Test':name,'Expected':str(expected),'Actual':str(actual),'Status':'PASS' if passed else 'FAIL'})
    def rejects(value):
        try: core.classify('Assay (%)',value)
        except ValueError: return True
        return False
    def blocked():
        try: core.require('qc','QA Reviewer')
        except PermissionError:return True
        return False
    for v,expected in [(94.9,'OOS'),(95,'PASS'),(100,'PASS'),(105,'PASS'),(105.1,'OOS')]:
        check('URS-01',f'Assay {v}%',expected,lambda v=v:core.classify('Assay (%)',v))
    check('URS-01','Low dissolution','OOS',lambda:core.classify('Dissolution (%)',76))
    check('URS-02','Negative input rejected',True,lambda:rejects(-1))
    check('URS-02','NaN rejected',True,lambda:rejects(float('nan')))
    check('URS-03','Risk scoring',(80,'High'),lambda:calculate_risk(5,4,4))
    check('URS-03','Minimum risk',(1,'Low'),lambda:calculate_risk(1,1,1))
    check('URS-03','Maximum risk',(125,'High'),lambda:calculate_risk(5,5,5))
    check('URS-04','QC denied QA permissions',True,blocked)
    check('URS-05','Audit table accessible',True,lambda:isinstance(read('audit_trail'),pd.DataFrame))
    check('URS-06','QA review table accessible',True,lambda:isinstance(read('qa_reviews'),pd.DataFrame))
    check('URS-07','CAPA table accessible',True,lambda:isinstance(read('capa'),pd.DataFrame))
    return tests

def validation(user,role):
    st.header('CSV / CSA verification centre')
    st.caption('Educational requirements traceability and automated functional checks.')
    if role in ('Admin','QA Reviewer') and st.button('Execute functional tests'):
        tests=verification_tests(); core.save_verification(user,tests); st.session_state['v2_tests']=tests
    if 'v2_tests' in st.session_state:
        df=pd.DataFrame(st.session_state['v2_tests']); p=int((df.Status=='PASS').sum())
        a,b,c=st.columns(3); a.metric('Tests',len(df)); b.metric('Passed',p); c.metric('Failed',len(df)-p)
        table(df)
        st.download_button('Download test evidence',df.to_csv(index=False).encode(),'PharmaIQ360_Verification.csv','text/csv')
    history=read('verification_runs'); st.subheader('Saved verification runs'); table(history.drop(columns=['results_json'],errors='ignore'))
    st.warning('A passed functional check does not constitute formal validation, regulatory compliance or production release.')

def report_bytes():
    data={t:read(t) for t in core.TABLES}
    summary=pd.DataFrame([{'Module':t,'Records':len(df)} for t,df in data.items()])
    states=pd.DataFrame([{'Batch':x,**core.state(x)} for x in data['batches'].batch_id])
    excel=BytesIO()
    with pd.ExcelWriter(excel,engine='openpyxl') as writer:
        for name,df in {'Summary':summary,'Batch status':states,**data}.items():
            export_safe(df).to_excel(writer,sheet_name=name[:31],index=False)
            ws=writer.sheets[name[:31]]; ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width=min(50,max(15,len(str(col[0].value))+4))
            from openpyxl.styles import Font,PatternFill
            for cell in ws[1]: cell.fill=PatternFill('solid',fgColor='123D32'); cell.font=Font(color='FFFFFF',bold=True)
    pdf=BytesIO(); styles=getSampleStyleSheet()
    story=[Paragraph('PharmaIQ 360 | Quality intelligence',styles['Title']),Paragraph('Educational quality summary • Generated '+datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),styles['Normal']),Spacer(1,14)]
    def make_table(rows,widths):
        t=Table(rows,colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#123D32')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#E7EFE8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7)])); return t
    story += [make_table([['Module','Records']]+[[k.replace('_',' ').title(),str(len(v))] for k,v in data.items()],[300,100]),Spacer(1,14),Paragraph('Batch review status',styles['Heading2'])]
    if not states.empty:
        story.append(make_table([['Batch','Decision support','OOS']]+[[Paragraph(escape(str(r.Batch)),styles['Normal']),Paragraph(escape(r.status),styles['Normal']),str(r.alerts)] for r in states.itertuples()],[110,240,50]))
    story += [Spacer(1,14),Paragraph('Simulated data and demo limits only. Not a batch release certificate or a validated pharmaceutical record.',styles['Normal']),Paragraph('Pritam Panda | M.Pharm | Educational portfolio',styles['Normal'])]
    SimpleDocTemplate(pdf).build(story)
    return summary,excel.getvalue(),pdf.getvalue()

def reports(user,role):
    st.header('Quality reporting')
    if role not in ('Admin','QA Reviewer'):
        st.info('Reports are restricted to Admin and QA Reviewer accounts.'); return
    summary,excel,pdf=report_bytes(); table(summary)
    a,b=st.columns(2)
    if a.download_button('Download detailed Excel',excel,'PharmaIQ360_Quality_Report.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'):
        core.note(user,'Excel export requested','Quality records only; authentication table excluded')
    if b.download_button('Download PDF summary',pdf,'PharmaIQ360_Quality_Summary.pdf','application/pdf'):
        core.note(user,'PDF export requested','Quality summary')

def architecture(user,role):
    st.header('System architecture & consulting workflow')
    st.markdown('**User requirements → Role-specific workflow → SQLite transactions → Quality rules → Review → Reporting**')
    table(pd.DataFrame([('Python','Quality rules, input checks and role guards'),('Streamlit','Forms, dashboards and role-specific demo navigation'),('SQLite','Existing and additive tables; parameterized writes'),('Pandas','Quality data summaries'),('ReportLab / openpyxl','PDF / Excel exports')],columns=['Technology','Purpose']))
    st.subheader('Demo responsibilities')
    table(pd.DataFrame([('QC Analyst','Register batch, capture QC results, initiate investigations, assess risk'),('QA Reviewer','Record findings, manage CAPA, review batch, export reports, run verification'),('Admin','Read records, run verification and export reports')],columns=['Role','Access']))
    st.caption('AI-assisted development; rule-based decision support, not machine learning. Educational demonstration only. Historical v1 activity entries are not retroactively reconstructed.')

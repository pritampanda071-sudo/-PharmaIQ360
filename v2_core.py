"""PharmaIQ 360: additive data layer for a LOCAL educational prototype."""
import hashlib
import hmac
import json
import math
import secrets
from contextlib import contextmanager, closing
from datetime import datetime, timezone

from database import connect, initialize_database
from qms import initialize_qms, calculate_risk
from quality import SPECIFICATIONS, evaluate_result

ROLES = {'admin': 'Admin', 'qc': 'QC Analyst', 'qa': 'QA Reviewer'}
TABLES = ('batches', 'qc_results', 'investigations', 'capa', 'risk_assessments',
          'audit_trail', 'qa_reviews', 'investigation_findings', 'capa_updates', 'verification_runs')

@contextmanager
def transaction():
    with closing(connect()) as c:
        c.execute('PRAGMA busy_timeout=5000')
        c.execute('BEGIN IMMEDIATE')
        try:
            yield c
            c.commit()
        except BaseException:
            c.rollback()
            raise

def init():
    initialize_database()
    initialize_qms()
    with closing(connect()) as c:
        c.executescript('''
        CREATE TABLE IF NOT EXISTS v2_users (
            username TEXT PRIMARY KEY, role TEXT NOT NULL, salt TEXT NOT NULL, hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS qa_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT, batch_id TEXT NOT NULL,
            reviewer TEXT NOT NULL, decision TEXT NOT NULL, reason TEXT NOT NULL,
            snapshot TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS investigation_findings (
            id INTEGER PRIMARY KEY AUTOINCREMENT, investigation_id INTEGER NOT NULL,
            reviewer TEXT NOT NULL, evidence TEXT NOT NULL, root_cause TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS capa_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT, capa_id INTEGER NOT NULL,
            reviewer TEXT NOT NULL, old_status TEXT NOT NULL, new_status TEXT NOT NULL,
            evidence TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS verification_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL,
            results_json TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        ''')

def _hash(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600_000).hex()

def users_exist():
    with closing(connect()) as c:
        return bool(c.execute('SELECT 1 FROM v2_users LIMIT 1').fetchone())

def setup(passwords):
    if set(passwords) != set(ROLES) or any(len(p)<10 or len(p)>128 for p in passwords.values()):
        raise ValueError('Each role needs a password of 10–128 characters.')
    if len(set(passwords.values())) != 3:
        raise ValueError('Choose three different passwords.')
    with transaction() as c:
        if c.execute('SELECT 1 FROM v2_users LIMIT 1').fetchone():
            raise ValueError('Accounts already configured.')
        for u, role in ROLES.items():
            salt = secrets.token_hex(16)
            c.execute('INSERT INTO v2_users VALUES (?,?,?,?)', (u, role, salt, _hash(passwords[u], salt)))
        audit(c, 'admin', 'Demo accounts initialized', 'Three local roles configured')

def login(username, password):
    u = username.strip().lower()
    if len(password)>128:
        return None
    with closing(connect()) as c:
        r = c.execute('SELECT role,salt,hash FROM v2_users WHERE username=?',(u,)).fetchone()
    salt = r[1] if r else '00'*16
    trial = _hash(password,salt)
    if not r or not hmac.compare_digest(trial,r[2]):
        return None
    with transaction() as c:
        audit(c,u,'Signed in','Local session')
    return u

def role(user):
    with closing(connect()) as c:
        r = c.execute('SELECT role FROM v2_users WHERE username=?',(user,)).fetchone()
    return r[0] if r else None

def require(user,*roles):
    if role(user) not in roles:
        raise PermissionError('This action is not permitted for your role.')

def audit(c, user, action, details):
    c.execute('INSERT INTO audit_trail (user_name,action,details) VALUES (?,?,?)', (user,action,details))

def note(user, action, details):
    require(user,*ROLES.values())
    with transaction() as c:
        audit(c,user,action,details)

def clean(value,label):
    value=str(value).strip()
    if not value or len(value)>4000:
        raise ValueError(f'{label} is required (maximum 4000 characters).')
    return value

def batch_exists(c,batch):
    if not c.execute('SELECT 1 FROM batches WHERE batch_id=?',(batch,)).fetchone():
        raise ValueError('Unknown batch.')

def register(user,batch,manufactured):
    require(user,'QC Analyst')
    batch=clean(batch,'Batch ID')
    if len(batch)>80:
        raise ValueError('Batch ID must be at most 80 characters.')
    with transaction() as c:
        if c.execute('SELECT 1 FROM batches WHERE batch_id=?',(batch,)).fetchone():
            raise ValueError('Batch ID already exists.')
        c.execute('INSERT INTO batches VALUES (?,?,?,?,?)',(batch,'Paracetamol','500 mg',user,str(manufactured)))
        audit(c,user,'Batch registered',batch)

def classify(test,value):
    if test not in SPECIFICATIONS or isinstance(value,bool) or not isinstance(value,(float,int)) or not math.isfinite(value) or value<0:
        raise ValueError('Enter a valid non-negative numeric result.')
    return evaluate_result(test,value)

def save_qc(user,batch,values):
    require(user,'QC Analyst')
    if set(values)!=set(SPECIFICATIONS):
        raise ValueError('All six test results are required.')
    rows=[(batch,k,float(v),classify(k,v)) for k,v in values.items()]
    with transaction() as c:
        batch_exists(c,batch)
        if c.execute('SELECT 1 FROM qc_results WHERE batch_id=?',(batch,)).fetchone():
            raise ValueError('QC records already exist for this batch. Start a new demo batch; original results cannot be overwritten.')
        c.executemany('INSERT INTO qc_results (batch_id,test_name,result,status) VALUES (?,?,?,?)',rows)
        audit(c,user,'QC results recorded',f'{batch}; {sum(r[3]=="OOS" for r in rows)} OOS alert(s)')
    return rows

def create_investigation(user,result_id,observation):
    require(user,'QC Analyst','QA Reviewer')
    observation=clean(observation,'Observation')
    with transaction() as c:
        row=c.execute("SELECT batch_id FROM qc_results WHERE id=? AND status='OOS'",(int(result_id),)).fetchone()
        if not row:
            raise ValueError('Select an existing OOS result.')
        if c.execute('SELECT 1 FROM investigations WHERE qc_result_id=?',(int(result_id),)).fetchone():
            raise ValueError('Investigation already exists.')
        cur=c.execute('INSERT INTO investigations (qc_result_id,batch_id,investigator,observation) VALUES (?,?,?,?)',(int(result_id),row[0],user,observation))
        audit(c,user,'Investigation created',f'{row[0]}; investigation {cur.lastrowid}; result {result_id}')

def review_investigation(user,inv,evidence,root):
    require(user,'QA Reviewer')
    evidence,root=clean(evidence,'Evidence'),clean(root,'Root cause')
    with transaction() as c:
        if not c.execute('SELECT 1 FROM investigations WHERE id=?',(int(inv),)).fetchone():
            raise ValueError('Investigation not found.')
        c.execute('INSERT INTO investigation_findings (investigation_id,reviewer,evidence,root_cause) VALUES (?,?,?,?)',(int(inv),user,evidence,root))
        c.execute("UPDATE investigations SET status='Findings recorded' WHERE id=?",(int(inv),))
        audit(c,user,'Investigation findings recorded',f'Investigation {inv}; findings preserved')

def create_capa(user,inv,corrective,preventive,owner,due):
    require(user,'QA Reviewer')
    vals=[clean(x,label) for x,label in zip((corrective,preventive,owner),('Corrective action','Preventive action','Responsible person'))]
    with transaction() as c:
        if not c.execute('SELECT 1 FROM investigation_findings WHERE investigation_id=?',(int(inv),)).fetchone():
            raise ValueError('Record investigation evidence and root cause before creating CAPA.')
        cur=c.execute('INSERT INTO capa (investigation_id,corrective_action,preventive_action,responsible_person,due_date,status) VALUES (?,?,?,?,?,?)',(int(inv),*vals,str(due),'Open'))
        audit(c,user,'CAPA created',f'CAPA {cur.lastrowid}; investigation {inv}')

def update_capa(user,capa_id,new,evidence):
    require(user,'QA Reviewer')
    evidence=clean(evidence,'Evidence / rationale')
    transitions={'Open': 'In progress','In progress':'Effectiveness review','Effectiveness review':'Closed'}
    with transaction() as c:
        r=c.execute('SELECT status,investigation_id FROM capa WHERE id=?',(int(capa_id),)).fetchone()
        if not r or transitions.get(r[0])!=new:
            raise ValueError('Invalid status transition.')
        if not c.execute('SELECT 1 FROM investigation_findings WHERE investigation_id=?',(r[1],)).fetchone():
            raise ValueError('Record investigation findings first.')
        c.execute('UPDATE capa SET status=? WHERE id=?',(new,int(capa_id)))
        c.execute('INSERT INTO capa_updates (capa_id,reviewer,old_status,new_status,evidence) VALUES (?,?,?,?,?)',(int(capa_id),user,r[0],new,evidence))
        audit(c,user,'CAPA status changed',f'CAPA {capa_id}: {r[0]} -> {new}; {evidence}')

def save_risk(user,batch,hazard,s,o,d):
    require(user,'QC Analyst','QA Reviewer')
    hazard=clean(hazard,'Hazard')
    if any(type(x) is not int or x not in range(1,6) for x in (s,o,d)):
        raise ValueError('Risk scores must be whole numbers 1–5.')
    rpn,level=calculate_risk(s,o,d)
    with transaction() as c:
        batch_exists(c,batch)
        c.execute('INSERT INTO risk_assessments (batch_id,hazard,severity,occurrence,detectability,rpn,risk_level) VALUES (?,?,?,?,?,?,?)',(batch,hazard,s,o,d,rpn,level))
        audit(c,user,'Risk assessment created',f'{batch}; RPN {rpn}; {level}')
    return rpn,level

def batch_state(c,batch):
    rows=c.execute('SELECT test_name,result,status FROM qc_results WHERE batch_id=? ORDER BY id',(batch,)).fetchall()
    counts={k:0 for k in SPECIFICATIONS}
    for k,v,s in rows:
        if k in counts:
            counts[k]+=1
    alerts=sum(s=='OOS' for k,v,s in rows)
    incomplete=len(rows)!=len(SPECIFICATIONS) or any(n!=1 for n in counts.values())
    if not incomplete:
        try:
            incomplete=any(classify(k,v)!=s for k,v,s in rows)
        except ValueError:
            incomplete=True
    high=c.execute("SELECT COUNT(*) FROM risk_assessments WHERE batch_id=? AND lower(risk_level)='high'",(batch,)).fetchone()[0]
    pending=c.execute("SELECT COUNT(*) FROM investigations WHERE batch_id=? AND status!='Findings recorded'",(batch,)).fetchone()[0]
    open_capa=c.execute("SELECT COUNT(*) FROM capa JOIN investigations ON capa.investigation_id=investigations.id WHERE investigations.batch_id=? AND capa.status!='Closed'",(batch,)).fetchone()[0]
    if alerts or high or pending or open_capa:
        status='Hold / investigate'
    elif incomplete:
        status='Testing / reconciliation required'
    else:
        status='Eligible for demo QA review'
    return {'status':status,'test_count':len(rows),'alerts':alerts,'high_risks':high,'pending_investigations':pending,'open_capa':open_capa,'incomplete':incomplete}

def state(batch):
    with closing(connect()) as c:
        batch_exists(c,batch)
        return batch_state(c,batch)

def review(user,batch,decision,reason):
    require(user,'QA Reviewer')
    reason=clean(reason,'Review rationale')
    with transaction() as c:
        batch_exists(c,batch)
        current=batch_state(c,batch)
        allowed=['Hold'] if current['status']!='Eligible for demo QA review' else ['Hold','Demo review recorded']
        if decision not in allowed:
            raise ValueError('Current evidence requires hold. No release action is available.')
        c.execute('INSERT INTO qa_reviews (batch_id,reviewer,decision,reason,snapshot) VALUES (?,?,?,?,?)',(batch,user,decision,reason,json.dumps(current)))
        audit(c,user,'QA review recorded',f'{batch}; {decision}; {reason}')

def save_verification(user,results):
    require(user,'QA Reviewer','Admin')
    with transaction() as c:
        c.execute('INSERT INTO verification_runs (username,results_json) VALUES (?,?)',(user,json.dumps(results)))
        audit(c,user,'Functional verification executed',f'{sum(x["Status"]=="PASS" for x in results)}/{len(results)} pass')

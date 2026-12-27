"""Independent, disposable synthetic data for each public browser session."""
import secrets
from datetime import date, timedelta
import v2_core as core
from database import connect
from contextlib import closing

def seed():
    # Local role checks remain in effect; random passwords are never exposed.
    core.init()
    if core.users_exist():
        return
    core.setup({role: secrets.token_urlsafe(24) for role in core.ROLES})
    today = date.today()
    core.register('qc', 'DEMO-001', today - timedelta(days=14))
    core.register('qc', 'DEMO-002', today - timedelta(days=7))
    core.register('qc', 'DEMO-003', today - timedelta(days=2))
    good = {'Assay (%)': 99.1, 'Dissolution (%)': 91.0, 'Friability (%)': .4,
            'Hardness (kgf)': 6.1, 'Disintegration (min)': 8.0,
            'Total Impurities (%)': .2}
    core.save_qc('qc', 'DEMO-001', good)
    core.save_qc('qc', 'DEMO-002', {**good, 'Assay (%)': 93.8, 'Dissolution (%)': 77.0})
    core.save_risk('qc', 'DEMO-001', 'Simulated packaging inspection', 2, 2, 2)
    core.save_risk('qc', 'DEMO-002', 'Simulated assay deviation', 5, 4, 4)
    with closing(connect()) as c:
        result_id = c.execute("SELECT id FROM qc_results WHERE batch_id=? AND test_name=?", ('DEMO-002','Assay (%)')).fetchone()[0]
    core.create_investigation('qc', result_id, 'Synthetic assay result below example limit.')
    with closing(connect()) as c:
        investigation_id = c.execute('SELECT id FROM investigations WHERE qc_result_id=?',(result_id,)).fetchone()[0]
    core.review_investigation('qa', investigation_id, 'Synthetic investigation record for demonstration.', 'Simulated sample preparation error.')
    core.create_capa('qa', investigation_id, 'Review sample preparation procedure.', 'Demonstrate analyst retraining.', 'Demo QA team', today + timedelta(days=14))
    core.review('qa','DEMO-001','Demo review recorded','All simulated test results meet demo limits.')

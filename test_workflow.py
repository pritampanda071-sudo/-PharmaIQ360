"""Functional checks for the synthetic demo; no Streamlit dependency."""
import tempfile
import unittest
from pathlib import Path
from datetime import date
from contextlib import closing

from database import set_workspace, reset_workspace, connect
from quality import SPECIFICATIONS
from qms import calculate_risk
import v2_core as core
from demo_workspace import seed

GOOD = dict(zip(SPECIFICATIONS, (100, 90, .3, 6, 9, .2)))

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.token = set_workspace(Path(self.temp.name)/"test.sqlite3")
        core.init()
        core.setup({'qc':'test-qc-pass-01','qa':'test-qa-pass-02','admin':'test-admin-pass-03'})
    def tearDown(self):
        reset_workspace(self.token)
        self.temp.cleanup()
    def test_all_qc_limits(self):
        for test,(lo,hi) in SPECIFICATIONS.items():
            with self.subTest(test=test):
                self.assertEqual(core.classify(test,lo),'PASS')
                if lo>0: self.assertEqual(core.classify(test,lo-.01),'OOS')
                if hi is not None:
                    self.assertEqual(core.classify(test,hi),'PASS')
                    self.assertEqual(core.classify(test,hi+.01),'OOS')
    def test_invalid_input(self):
        for v in (-1,float('nan'),float('inf'),True,'100'):
            with self.subTest(value=v),self.assertRaises(ValueError):
                core.classify('Assay (%)',v)
    def test_fmea_score(self):
        for x,y,z,rpn,level in [(1,1,1,1,'Low'),(2,2,5,20,'Medium'),(3,4,5,60,'High'),(5,5,5,125,'High')]:
            self.assertEqual(calculate_risk(x,y,z),(rpn,level))
    def test_login_and_reinitialization(self):
        self.assertEqual(core.login('QC','test-qc-pass-01'),'qc')
        self.assertIsNone(core.login('qc','wrong-password'))
        self.assertIsNone(core.login('missing','wrong-password'))
        with self.assertRaises(ValueError):
            core.setup({'qc':'new-qc-password','qa':'new-qa-password','admin':'new-admin-password'})
    def test_role_permission(self):
        with self.assertRaises(PermissionError):
            core.register('qa','B01',date.today())
        core.register('qc','B01',date.today())
        with self.assertRaises(PermissionError):
            core.review('qc','B01','Hold','Not allowed')
    def test_qc_outcome(self):
        core.register('qc','B02',date.today())
        self.assertEqual(core.state('B02')['status'],'Testing / reconciliation required')
        core.save_qc('qc','B02',GOOD)
        self.assertEqual(core.state('B02')['status'],'Eligible for demo QA review')
        with self.assertRaises(ValueError): core.save_qc('qc','B02',GOOD)
        core.review('qa','B02','Demo review recorded','Synthetic pass')
    def test_oos_hold(self):
        core.register('qc','B03',date.today())
        core.save_qc('qc','B03',{**GOOD,'Assay (%)':94})
        self.assertEqual(core.state('B03')['alerts'],1)
        self.assertEqual(core.state('B03')['status'],'Hold / investigate')
        with self.assertRaises(ValueError): core.review('qa','B03','Demo review recorded','Not allowed')
    def test_high_risk_hold(self):
        core.register('qc','B04',date.today())
        core.save_qc('qc','B04',GOOD)
        self.assertEqual(core.save_risk('qc','B04','Demo hazard',5,4,4),(80,'High'))
        self.assertEqual(core.state('B04')['status'],'Hold / investigate')
        with self.assertRaises(ValueError): core.save_risk('qc','B04','Invalid score',6,4,4)
    def test_isolated_sample_workspace(self):
        core.register('qc','PRIVATE-TEST',date.today())
        with tempfile.TemporaryDirectory() as d:
            token=set_workspace(Path(d)/'isolated.sqlite3')
            try:
                seed()
                seed()
                with closing(connect()) as c:
                    self.assertEqual(c.execute('SELECT COUNT(*) FROM batches').fetchone()[0],3)
                    self.assertEqual(c.execute('SELECT COUNT(*) FROM qc_results').fetchone()[0],12)
                    self.assertEqual(c.execute('SELECT COUNT(*) FROM batches WHERE batch_id=?',('PRIVATE-TEST',)).fetchone()[0],0)
                self.assertEqual(core.state('DEMO-002')['status'],'Hold / investigate')
                self.assertEqual(core.state('DEMO-001')['status'],'Eligible for demo QA review')
                with closing(connect()) as c:
                    cid=c.execute('SELECT id FROM capa').fetchone()[0]
                with self.assertRaises(ValueError): core.update_capa('qa',cid,'Closed','Skipping steps')
                for state in ['In progress','Effectiveness review','Closed']:
                    core.update_capa('qa',cid,state,'Synthetic evidence')
                self.assertEqual(core.state('DEMO-002')['open_capa'],0)
                self.assertEqual(core.state('DEMO-002')['status'],'Hold / investigate')
            finally:
                reset_workspace(token)
        with closing(connect()) as c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM batches').fetchone()[0],1)
            self.assertEqual(c.execute('SELECT COUNT(*) FROM batches WHERE batch_id=?',('PRIVATE-TEST',)).fetchone()[0],1)

if __name__ == '__main__':
    unittest.main()

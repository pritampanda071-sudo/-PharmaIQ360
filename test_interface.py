"""Streamlit smoke tests; run from repository root."""
import os
from pathlib import Path
import unittest
from streamlit.testing.v1 import AppTest

class InterfaceTests(unittest.TestCase):
    def test_demo_navigation_and_footer(self):
        os.environ.pop('PHARMAIQ_LOCAL_MODE',None)
        at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'), default_timeout=40).run()
        self.assertFalse(at.exception)
        self.assertTrue(any('Developed by Pritam Panda' in str(m.value) for m in at.markdown))
        self.assertEqual(len(at.text_input),0)
        at.button(key='demo_qa').click().run()
        self.assertFalse(at.exception)
        for page in ['Dashboard','Batch Registration','Smart LIMS','OOS Investigation',
                     'CAPA Management','Risk Assessment','QA Review','Audit Trail',
                     'Validation Centre','Reports','System Architecture']:
            at.sidebar.radio[0].set_value(page).run()
            self.assertFalse(at.exception, page)
        at.sidebar.radio[0].set_value('Validation Centre').run()
        next(b for b in at.button if b.label=='Execute functional tests').click().run()
        self.assertFalse(at.exception)
        self.assertEqual({m.label: str(m.value) for m in at.metric}.get('Passed'), '15')
        self.assertEqual({m.label: str(m.value) for m in at.metric}.get('Failed'), '0')
        next(b for b in at.sidebar.button if b.label=='Switch demo role').click().run()
        self.assertFalse(at.exception)
        at.button(key='demo_qc').click().run()
        self.assertFalse(at.exception)
        at.sidebar.radio[0].set_value('Batch Registration').run()
        self.assertFalse(at.exception)
        next(b for b in at.sidebar.button if b.label=='Reset sample workspace').click().run()
        self.assertFalse(at.exception)
        self.assertTrue(any(b.key=='demo_qc' for b in at.button))

if __name__ == '__main__':
    unittest.main()

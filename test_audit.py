import unittest, json
from pathlib import Path
from audit import compare, distance, norm
class AuditTest(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(norm('۰١۲۳ ي ك'), '0123 ی ک')
    def test_edit_distance(self):
        self.assertEqual(distance('kitten','sitting'),3)
        self.assertEqual(distance('','x'),1)
    def test_exact_id_and_negative_control(self):
        baseline=compare('شماره\n۰۷۰۷۹۱','شماره\n۰۷۰۷۹۱','070791','۰۷۰۷۹۱')
        self.assertTrue(baseline['exactId'])
        self.assertEqual(baseline['cer'],0)
        changed=compare('شماره\n۰۷۰۷۹۱','شماره\n۰۷۰۷۹۲','070791','۰۷۰۷۹۲')
        self.assertFalse(changed['exactId'])
        self.assertGreater(changed['cer'],0)
        self.assertFalse(compare('x','x','070791','70791')['exactId'])
    def test_saved_records(self):
        d=json.loads((Path(__file__).parent/'data/results.json').read_text())
        self.assertEqual(len(d['records']),12)
        for r in d['records']:
            self.assertEqual(r['exactId'], r['recognizedId']==r['identifier'])
            self.assertGreater(r['characters'],0)
            self.assertEqual(r['lineDeficit'],max(0,r['referenceLines']-r['recognizedLines']))
        self.assertTrue(any(r['cer']>0 for r in d['records']))
if __name__=='__main__': unittest.main()

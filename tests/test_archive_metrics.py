import csv, hashlib, json, unittest
from pathlib import Path
from score import wilson, poisson
from stats import stats

ROOT = Path(__file__).resolve().parents[1]
def read_csv(name):
    with (ROOT / name).open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))

class TestHistoricalMetrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dev = read_csv('development.csv')
        cls.holdout = read_csv('holdout.csv')
        cls.metrics = stats(cls.dev, 'dev') + stats(cls.holdout, 'reserve')
        cls.expected = json.loads((ROOT/'examples/expected.json').read_text())
    def test_original_hashes(self):
        for line in (ROOT/'ORIGINAL-SHA256.txt').read_text().splitlines():
            sha, name = line.split('  ', 1)
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(), sha, name)
    def test_aggregate_exact(self):
        self.assertEqual(self.metrics, json.loads((ROOT/'metrics.json').read_text()))
    def test_failed_gate(self):
        self.assertEqual(wilson(30,36), [0.68109,0.9213])
        self.assertLess(wilson(30,36)[0], .70)
        self.assertIsNone(poisson(0,0))
        self.assertEqual(len(self.holdout),95)
        records=[x for x in self.metrics if x['set']=='reserve' and x['stratum']=='AB']
        self.assertEqual({r['method']:r['tp'] for r in records}['II'],30)
    def test_nonadjudicated_controls(self):
        row=next(r for r in self.metrics if r['set']=='reserve' and r['stratum']=='unknown' and r['method']=='II')
        self.assertEqual((row['n'],row['processed'],row['unmatched']), (30,29,3))
        self.assertIsNone(row['FP'])
        self.assertIsNone(row['precision'])
    def test_historical_example_counts(self):
        rows={r['group']:r for r in self.holdout}
        for tag in ('positive','unannotated_control'):
            example=self.expected[tag]; row=rows[example['group']]
            for method,count in example['method_counts'].items():
                self.assertEqual(count,int(row[method+'_other'])+int(row[method] or 0), (tag,method))
        self.assertEqual(rows[self.expected['positive']['group']]['II'],'1')
        self.assertEqual(rows[self.expected['unannotated_control']['group']]['category'],'')
    def test_example_manifest(self):
        m=read_csv('examples/cmt1434_manifest.csv')
        self.assertEqual(len(m),13)
        self.assertEqual(len({r['sha256'] for r in m}),13)
        self.assertTrue(all(r['group']=='cmt1434' and r['source']=='train' for r in m))

if __name__=='__main__':
    unittest.main()

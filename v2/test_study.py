import unittest,itertools,random,json,csv,math
from collections import Counter
import numpy as np
from study import OUT,sample,lock,hypothesis_draws,SEEDS
from search import make_input,plan,domain,edit,observe,amplify,contrast,cost
from targets import TASKS

class SearchTests(unittest.TestCase):
    def test_origin(self):
        t=TASKS['numpy.sum:axis']
        x=make_input(t,[1.,2.,3.])
        np.testing.assert_array_equal(x,x.T)
        self.assertEqual(observe(t,x),'same')
        self.assertEqual(amplify(t,x,0)[0],'unresolved')
        self.assertEqual(amplify(t,x,1)[2:],(1,1))
    def test_exhaustion(self):
        t=TASKS['numpy.any:axis']
        x=make_input(t,[1,2,3])
        self.assertEqual(amplify(t,x)[0],'exhausted')
    def test_measure(self):
        self.assertEqual(contrast(np.array([1]),np.array([np.nan])),'special')
        self.assertEqual(contrast(np.array([1]),np.array([1+1e-9])),'same')
        self.assertEqual(contrast(np.array([1,2]),np.array([1])),'shape')
    def test_cost_two(self):
        t=TASKS['numpy.quantile:method']
        x=make_input(t,[1,2,1,0,0,0,0])
        self.assertEqual(amplify(t,x)[3],2)
    def test_unique(self):
        for t in TASKS.values():
            x=make_input(t,[1.,0.,.25])
            p,l=domain(x)
            self.assertEqual(len(p),len(set(edit(x,i,l).tobytes() for i in p)))
            order=plan(t,x,p)
            self.assertEqual(sorted(order),list(range(len(p))))
            self.assertEqual([cost(p[i]) for i in order],sorted(map(cost,p)))
    def test_scalar_oracles(self):
        # Independent positional expectations for common option families.
        import statistics
        for v in itertools.product((-1.,0.,1.),repeat=3):
            for name,f in [('sum',sum),('prod',math.prod),('mean',statistics.mean),('median',statistics.median),
                           ('min',min),('max',max),('any',any),('all',all)]:
                t=TASKS['pandas.DataFrame.'+name+':axis']
                x=make_input(t,v)
                x[0,1]=9
                for axis in (0,1):
                    np.testing.assert_allclose(t.call(x,axis),[f(row.tolist()) for row in (x.T if axis==0 else x)])
    def test_dp_vs_brute(self):
        from suites import minimal_suite
        rng=random.Random(7219)
        for _ in range(40):
            masks=[rng.randrange(32) for i in range(7)]
            costs=[rng.randint(1,2) for i in masks]
            best=minimal_suite(masks,costs)
            def union(indices):
                m=0
                for i in indices:m|=masks[i]
                return m
            opts=[(n,sum(costs[i] for i in ids),ids) for n in range(8)
                  for ids in itertools.combinations(range(7),n) if union(ids)==union(range(7))]
            self.assertEqual(best,min(opts))

class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=list(map(json.loads,(OUT/'trials.jsonl').read_text().splitlines()))
        cls.h=[r for r in cls.rows if r['base']=='same']
    def test_provenance(self):
        self.assertEqual(lock(),json.loads((OUT/'lock.json').read_text()))
        self.assertEqual(len({tuple(r['vector']) for r in self.rows}),len(self.rows))
        self.assertEqual(Counter(r['target'] for r in self.rows),Counter({k:10 for k in TASKS}))
        for r,b in zip(self.rows,sample(),strict=True):self.assertTrue(all(r[k]==v for k,v in b.items()))
    def test_minimal(self):
        for r in self.h:
            queries,price=r['hits']['lens'][0]
            if queries is not None:self.assertEqual(price,r['minimum'])
            if r['minimum'] is None:self.assertFalse(any(k in ('finite','special','shape') for k in r['kinds']))
    def test_hypothesis_budget(self):
        for n in {len(r['kinds']) for r in self.h}:
            for s in SEEDS:
                draws=hypothesis_draws(n,s)
                self.assertEqual(len(draws),4)
                self.assertTrue(all(0<=i<n for i in draws))
    def test_summary(self):
        with (OUT/'comparison.csv').open() as f:
            for x in csv.DictReader(f):
                if x['stratum']!='all':continue
                for i in range(1,5):
                    n=sum(sum(1 for j,c in r['hits'][x['method']] if j and j<=i)/len(r['hits'][x['method']]) for r in self.h)
                    self.assertAlmostEqual(n,float(x['try'+str(i)]),delta=.00051)
    def test_transfer(self):
        d=json.loads((OUT/'transfer.json').read_text())
        self.assertFalse({tuple(r['vector']) for r in self.rows}&{tuple(r['vector']) for r in d['records']})
        for r in d['records']:
            def union(ids):
                m=0
                for i in ids:m|=r['masks'][i]
                return m
            self.assertEqual(union(r['optimal']),union(range(len(r['masks']))))
            self.assertLessEqual(len(r['optimal']),len(r['greedy']))
    def test_history(self):
        d=json.loads((OUT/'history.json').read_text())
        self.assertEqual(len(set(r['issue'] for r in d)),37)
        issues={r['issue'] for r in d if r['status']=='reproduced'}
        for row in json.loads((OUT/'history-transfer.json').read_text()):
            self.assertIn(int(row['issue']),issues)
            self.assertTrue(row['eligible'])
            if row['hits']['lens']:self.assertNotEqual(row['old'],row['fixed'])

if __name__=='__main__':unittest.main()

import itertools,random,unittest
from examplelens9 import run
from lens9 import *
from common9 import read
def brute(bits,ans,rho):
    labels={t for t in ans if t is not None}
    if not labels:return None
    possible=set()
    for a,b in itertools.product([None,*range(len(bits))],[None,*range(len(bits[0]))]):
        mass={y:sum((1+sum(u for j,u in enumerate(row) if j!=b))*(1-rho if i==a else 1)
                    for i,row in enumerate(bits) if ans[i]==y) for y in labels}
        top=max(mass.values())
        if top==0:return None
        possible.update(k for k,v in mass.items() if v==top)
    return next(iter(possible)) if len(possible)==1 and ans.count(next(iter(possible)))>=2 else None
class LensTests(unittest.TestCase):
    def test_brute(self):
        rng=random.Random(3109)
        for _ in range(650):
            m=rng.randrange(1,7);n=rng.randrange(1,6)
            bits=[[rng.randint(0,1) for _ in range(n)] for _ in range(m)]
            ans=[rng.choice([None,0,1,2]) for _ in bits]
            for rho in (0,.25,.5,.75,1):
                self.assertEqual(brute(bits,ans,rho),infer9(bits,ans,rho))
    def test_review(self):
        self.assertEqual([y['tier'] for y in run(read('observations.json'))['answers']],['strict','review','abstain'])
    def test_misaligned(self):
        x=read('observations.json');x['observations']['B'].pop()
        with self.assertRaises(ValueError):run(x)
    def test_survival(self):
        a=np.random.default_rng(0).random((20,5))
        np.testing.assert_allclose(robust(a),np.min([np.delete(a,i,axis=1).mean(axis=1) for i in range(5)],axis=0))
    def test_budget(self):
        x=read('issue.json');x['budget']=8
        r=run(x);self.assertTrue(set(r['anchor'][:6])<=set(r['suite']))
        self.assertEqual(len(set(r['suite'])),8)
        x['budget']=4;self.assertEqual(r['suite'][:4],run(x)['suite'])
    def test_permutation(self):
        x=read('issue.json');r=run(x);x['candidates'].reverse()
        self.assertEqual(r,run(x))
    def test_missing(self):
        self.assertEqual(schedule([]),{})
        self.assertEqual(schedule(['test_only'])['examplelens9'],['test_only'])
    def test_limits(self):
        for n in [0,33]:
            with self.assertRaises(ValueError):run(dict(candidates=['sample'],budget=n))
        with self.assertRaises(ValueError):run(dict(candidates=['t','t']))
    def test_clean(self):
        self.assertNotIn('testCsvShort',redact('testCsvShort fails on empty data',['testCsvShort']))
    def test_nodata(self):
        self.assertIsNone(infer9([[1],[1]],[None,None]))
    def test_invalid(self):
        with self.assertRaises(ValueError):infer9([[1],[1,0]],[0,1])
if __name__=='__main__':unittest.main()

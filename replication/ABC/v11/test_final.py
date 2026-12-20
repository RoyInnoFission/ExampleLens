import unittest
from oracle11 import propose,decode,candidates
from protected import maximize
from robustness import neighbourhood
from rounding import reference
from common import read,rows

class FinalTests(unittest.TestCase):
    def test_generated_round_trip(self):
        from round_tool import run
        z=run(dict(candidates=[[12349,4,2],[125,2,1],[-10075,3,2]]))
        for w in z['examples']:w['answer']=int(reference(w['input'],'HALF_UP'))
        z['examples'][0]['answer']+=1000
        result=run(z)
        self.assertTrue(result['surviving_rules'])
        for item in result['results']:
            if item['expected'] is not None:
                self.assertEqual(item['expected'],int(reference(item['input'],'HALF_UP')))

    def test_monotonic(self):
        ext=rows('extension-audit.csv')
        for panel in 'ABC':
            c=[int(r['always']) for r in ext if r['panel']==panel]
            self.assertEqual(len(c),3)
            self.assertEqual(c,sorted(c))
        for p in ['cells8','cells9','cells12','cells16','cells18']:
            s=[r for r in rows('synthesis-stress.csv') if r['design']==p]
            self.assertEqual(len(s),9)
            self.assertTrue(all(int(r['always'])<=int(r['clean'])<=815 for r in s))

    def test_midpoint(self):
        a=('0',)*16+('x','b')
        b=('1','1')+('0',)*14+('y','b')
        y=dict.fromkeys(range(8),'0'); y[0]='1'
        self.assertEqual(decode([dict(a=a,b=b)],y),([None,'b'],2))
        y[3]='!';y[4]='!'
        self.assertEqual(decode([dict(a=a,b=b)],y),([None,None],0))

    def test_exhaustive_small(self):
        a=('0',)*16+('1','2','3')
        b=('1',)*3+('0',)*13+('2','2','3')
        c=('0',)*14+('1','1')+('1','4','3')
        vs=[dict(a=a,b=b,c=c)];d=maximize(vs)
        self.assertEqual(d['guaranteed'],7)
        ix=d['indices'];count=0
        for rule in (a,b,c):
            ok={0,1,2}
            for y in neighbourhood([a,b,c],ix,[rule[i] for i in ix]):
                z,n=decode(vs,dict(zip(ix,y)))
                self.assertGreater(n,0)
                for i,u in enumerate(z):
                    if u is None:ok.discard(i)
                    else:self.assertEqual(u,rule[16+i])
            count+=len(ok)
        self.assertEqual(count,7)

    def test_round(self):
        for x,y in [(125,12),(-125,-12),(135,14),(-135,-14)]:
            self.assertEqual(reference((x,2,1),'HALF_EVEN'),str(y))
        self.assertEqual(reference((-125,2,1),'HALF_CEIL'),'-12')
        self.assertEqual(reference((-125,2,1),'HALF_FLOOR'),'-13')

    def test_example_budget(self):
        r=read('round-demo.json');calls=[]
        def ask(i):
            calls.append(i)
            return r['examples'][i]['answer']
        z=propose('round',[a['input'] for a in r['examples']],r['candidates'],ask)
        self.assertEqual(len(calls),8)
        self.assertEqual(len(set(calls)),8)
        self.assertEqual([a['expected'] for a in z['results']],['123','102','-1008',None])

    def test_overlap(self):
        r=read('round-demo.json');pool=[a['input'] for a in r['examples']]
        with self.assertRaises(ValueError):candidates('round',pool,pool[:1])

    def test_posthoc(self):
        z=read('issue133.json')
        self.assertNotIn(z['input'],read('decimal-bank.json')['challenge'])
        self.assertEqual(z['observations']['currency.js@1.1.4'],'124')
        self.assertEqual(z['observations']['currency.js@1.2.0'],z['reference'])
        self.assertEqual(z['predicted'],z['reference'])
        self.assertEqual(len([w for w in read('money-changes.json') if w['change']=='repair']),110)

    def test_denominators(self):
        got=[r for r in rows('final-summary.csv') if r['pkg']=='all']
        self.assertEqual(sum(int(r['n']) for r in got),6369086)
        self.assertEqual(sum(int(r['releases']) for r in got),852)
        self.assertEqual(len(rows('witnesses.csv')),1113)

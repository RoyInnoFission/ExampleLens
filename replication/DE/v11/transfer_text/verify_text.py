"""Network-free verification using only local evidence. Never runs target libraries."""
from core import *
from portable import portable
import unittest
def csvrows(n):return list(csv.DictReader((X/n).read_text(encoding='utf8').splitlines()))
class Study(unittest.TestCase):
    def test_locks(self):
        for f in ['forecast-lock','run-lock','forward-lock','second-engine']:check(f+'.json')
    def test_interface(self):
        data=readfile('portable-demo.json');known=data.pop('answers')
        q=portable(data);self.assertNotIn('results',q)
        calls=[]
        def ask(j):
            calls.append(j)
            return known[str(j)]
        y=portable(data,ask)
        self.assertEqual(len(set(calls)),8);self.assertEqual(len(calls),8)
        self.assertEqual([z['expected'] for z in y['results']],['1,1,1,1,1','1,2',None,'2,1'])
        data['tests'][0]=data['pool'][1]
        with self.assertRaises(ValueError):portable(data,ask)
    def test_official_data(self):
        gold=readfile('answers.gz');xs=readfile('inputs.gz');pool={''.join(t) for t in examples()}
        for v,ls in xs.items():
            self.assertEqual(len(set(ls)),len(ls));self.assertFalse(pool.intersection(ls))
            m=len(ls)//2
            for i,s in enumerate(ls[:m]):
                self.assertEqual(sum(map(int,gold[v][i].split(','))),len(s))
                self.assertEqual(ls[i+m],''.join(blocks(s)))
                self.assertEqual(gold[v][i+m],'2,1,'+gold[v][i]+',1,2')
        em=readfile('emoji.gz');self.assertEqual(em['n'],3771)
        self.assertFalse(set(em['inputs']) & set().union(*xs.values()))
        self.assertTrue(all(sum(map(int,y.split(',')))==len(x) for x,y in zip(em['inputs'],em['labels'],strict=True)))
    def test_coverage(self):
        flow=csvrows('flow.csv');self.assertEqual(len(flow),104)
        executed=[r for r in flow if r['final']=='ran']
        self.assertEqual(len(executed),64);self.assertEqual(len(set(r['family'] for r in executed)),5)
        self.assertEqual(sum(int(r['unstable']) for r in executed),0)
        self.assertEqual(sum(r['first']=='ran' for r in executed),48)
        self.assertEqual(sum(r['panel']=='E' for r in executed),11)
    def test_confirmations(self):
        delta=csvrows('changes.csv');e=readfile('evidence.json')
        self.assertEqual(sum(r['classification']=='repair' for r in e),5)
        for r in e:
            selected=[d for d in delta if all(d[k]==r[k] for k in ['pkg','before','after','subset'])]
            self.assertEqual(len(selected),1)
            self.assertGreater(int(selected[0]['guard_hits']),0)
            self.assertGreater(int(selected[0]['exact_hits']),0)
    def test_independent_counts(self):
        # Recount outcome classes directly, without relying on the scorer's category branches.
        gold=readfile('answers.gz');raw=readfile('inputs.gz')
        pr=readfile('forecasts.gz');em=readfile('emoji.gz');ef=readfile('emoji-forecast.gz')
        drift=readfile('drift.json');obs=readfile('forward-traces.gz')
        total=Counter();sites=Counter()
        for r in csvrows('flow.csv'):
            if r['final']!='ran':continue
            v=r['edition'];a=obs[r['key']]['forward']
            y=gold[v][:];x=raw[v][:];p=pr[v]['pred']['exact'][:]
            self.assertEqual(p,pr[v]['pred']['icu'])
            if v>='15.1.0':
                y+=em['labels'];x+=em['inputs'];p+=ef['pred']['exact']
            avoid=set(map(chr,drift[v]))
            for s,h,z,t in zip(x,p,a,y,strict=True):
                assert z!=None
                total['n']+=1;total['wrong']+=z!=t
                if not avoid.isdisjoint(s):continue
                total['issued']+=1
                if z!=h:
                    if h==t:total['hits']+=1
                    else:total['bad']+=1
        data=[z for z in csvrows('summary.csv') if z['scope']=='all' and z['method']=='guard']
        for k in ['n','wrong','hits','issued']:self.assertEqual(total[k],sum(int(r[k]) for r in data))
        self.assertEqual(total['bad'],0)
        print('Independently checked',dict(total))
    def test_recurrence(self):
        m={r['release']:r['joined'] for r in csvrows('flag.csv') if json.loads(r['prefix'])=='\n'}
        self.assertEqual([m['graphemeu@'+v] for v in ['0.7.1','0.7.2','0.8.1','0.9.0','0.10.0']],['0','1','1','0','0'])
def main():
    if not __debug__:raise RuntimeError('Run without -O')
    if (X/'checksums.json').exists():check('checksums.json')
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Study)
    if not unittest.TextTestRunner().run(suite).wasSuccessful():raise SystemExit(1)
    sys.argv=[sys.argv[0],str(X)]
    from plan import plan,infer
    plan(True)
    em=readfile('emoji.gz');p=readfile('emoji-forecast.gz')
    assert dict(host=p['host'],**infer([''.join(t) for t in examples()]+em['inputs'],p['host'][-1]))==p
    from score import make
    make()
    print('Text checks passed')
if __name__=='__main__':main()

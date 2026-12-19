import inspect,json,unittest
from panel import OUT,ROOT,MUTANTS,mutation,target,sha
from history_mine import scan,lock

class Evidence(unittest.TestCase):
    def read(self,name):return json.loads((OUT/(name+'.json')).read_text())
    def test_lock(self):
        self.assertEqual(lock(),self.read('historical-lock'))
    def test_guard(self):
        for i,m in enumerate(MUTANTS):
            before=target(i).__defaults__
            with self.assertRaises(ArithmeticError):
                with mutation(i):
                    self.assertEqual(inspect.signature(target(i)).parameters[m[2]].default,m[3])
                    raise ArithmeticError()
            self.assertIs(target(i).__defaults__,before)
    def test_parser(self):
        patch='+++ b/lib.py\n@@\n-a=s.nunique()\n+a=s.nunique(dropna=False)'
        self.assertEqual([x['after'] for x in scan(patch)],[False])
        for p in [patch.replace('lib.py','tests/test_lib.py'),patch.replace('dropna=False','dropna=v'),
                  patch.replace('dropna=False','dropna=False,axis=0'),patch.replace('=s.nunique(dropna','=q.nunique(dropna')]:
            self.assertFalse(list(scan(p)))
    def test_stability(self):
        g=self.read('generated')['runs']
        self.assertEqual(g['-1'],g['-2'])
        self.assertEqual(len(g),29)
        self.assertEqual(sum(v=='passed' for v in g['-1'].values()),65)
        for p in [*ROOT.glob('typed/*'),*ROOT.glob('generated/*')]:
            if (p/'record.json').exists():
                self.assertEqual(sha(p/'test_subjects.py'),json.loads((p/'record.json').read_text())['sha256'])
    def test_counterfactual(self):
        g=self.read('generated')['scores']
        for key,val in self.read('budget').items():
            self.assertEqual(len(val['calls']),20)
            self.assertEqual([r['id'] for r in val['trials'] if r['hit']],g['typed/'+key+'/']['killed'])
    def test_explanation(self):
        d=self.read('ablation')
        self.assertEqual([int(i) for i,(a,b) in d['values'].items() if a!=b],list(range(12)))
        self.assertEqual([len(x) for x in d['union'].values()],[26,25,25,26,27])
    def test_archive(self):
        data=self.read('ampyfier')
        for key,kills in [('original',[9,11]),('amplified',[8,9,10,11])]:
            d=data[key]
            self.assertEqual(d['first'],d['second'])
            self.assertEqual(kills,[int(i) for i,v in d['kills'].items() if v])
    def test_predicate(self):
        checks=self.read('receiver-audit')
        self.assertEqual(len(checks),14)
        self.assertEqual([p['predicate'] for x in checks for p in x.get('probes',[])],[[False,True],[False,False],[False,False]])
if __name__=='__main__':unittest.main()

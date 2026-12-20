import unittest
from reference11 import *
from lens11 import *
from analyze11 import same,transitions
class Suite(unittest.TestCase):
    def test_december(self):
        z=dates([2018,12,31,1])
        self.assertEqual((z['isoWeek'],z['isoYear']),(1,2019))
        self.assertEqual(z['addMonths'],20190131)
    def test_february(self):
        self.assertEqual(dates([1900,1,31,1])['addMonths'],19000228)
        self.assertEqual(dates([2000,1,31,1])['addMonths'],20000229)
        self.assertEqual(dates([2020,2,29,1])['addYears'],20210228)
    def test_stats(self):
        z=stats([10**16,1,2,-10**16,3]);self.assertEqual(z['sum'],6)
        self.assertEqual(z['mad'],1)
    def test_ambiguous(self):
        x={'a':('2','4','6','8'),'b':('2','4','5','11')}
        r=infer([x,x],{0:'2',1:'4',2:'6'},[3])
        self.assertEqual(r['two_exact'],['8']);self.assertEqual(r['el11'],[None])
    def test_recover(self):
        x={'a':('2','4','6','8')}
        z=infer([x,x],{0:'2',1:'3',2:'6'},[3])
        self.assertEqual(z['el11'],['8']);self.assertEqual(z['two_exact'],[None])
        self.assertEqual(infer([x,{}],{0:'2'},[3])['el11'],[None])
    def test_exhaustive(self):
        v=list(itertools.product('01',repeat=4))
        t={str(i):x for i,x in enumerate(v) if i%3==0}
        for truth in t.values():
            for mask in range(4):
                known={i:str(int(truth[i])^(mask==i)) for i in range(3)}
                pred=infer([t,t],known,[3])['el11'][0]
                self.assertIn(pred,[None,truth[3]])
    def test_budget(self):
        observed=[]
        def ask(i):
            self.assertLess(i,16);observed.append(i);return '1'
        z=schedule([(i,) for i in range(16)],ask,[tuple('1'*16)])
        self.assertEqual(list(z),observed);self.assertEqual(len(z),8)
    def test_missing(self):
        self.assertFalse(same(None,None));self.assertFalse(same('10','11'))
    def test_stability(self):
        entries=[dict(pkg='a',key='a'+v,t=v,ver='1.0.'+v) for v in ['1','2']]
        m={r['key']:dict(status='ran',forward={'x':[r['t']]},reverse_differences={}) for r in entries}
        self.assertEqual(len(list(transitions(entries,m,{'x':['2']}))),1)
        m['a1']['reverse_differences']={'x':{'0':'2'}}
        self.assertEqual(len(list(transitions(entries,m,{'x':['2']}))),0)
if __name__=='__main__':unittest.main()

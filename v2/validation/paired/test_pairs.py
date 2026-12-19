import json,unittest
from paired import H,SEEDS,prepare,read,spec,verify,CASES
from checks import valid,expected,classify
class PairedTests(unittest.TestCase):
    def test_locks(self):
        self.assertEqual(read('freeze.json'),verify())
        self.assertEqual(read('design-lock.json'),spec())
    def test_negative_control(self):
        a=read('regression-checks.json')
        self.assertEqual([k for k,v in a.items() if v['old']['regression']=='pass'],['wiggle'])
        self.assertEqual(a['radix']['old']['remaining_defect'],'pass')
        self.assertEqual(a['radix']['fix']['remaining_defect'],'AssertionError')
    def test_timeout(self):
        self.assertEqual(classify(['limit',None],['ok',1],1),'inconclusive')
    def test_wrong_fixed_output(self):
        self.assertEqual(classify(['ok',1],['ok',3],2),'fixed_fails')
        self.assertEqual(classify(['exception','IndexError'],['ok',2],2),'exception')
    def test_bounds(self):
        self.assertFalse(valid('range',[1,0,2]))
        self.assertFalse(valid('radix',[-1,0,2]))
        self.assertFalse(valid('scale',[-1,0,0]))
        self.assertEqual(expected('indexed',[1,1,2],False),['error','IndexError'])
    def test_locked_planner(self):
        x,o,c=prepare(SEEDS[0],'order','real')
        self.assertEqual(x[1+o['lens'][6]],[4,2,3,4])
        self.assertEqual(len(x),len(set(tuple(y) for y in x)))
        self.assertEqual(sorted(c),[c[i] for i in o['lens']])
    def test_recorded_results(self):
        total=read('totals.json')
        for key,n,z in [('fixed_seeds',17,5),('parent_inputs',19,6)]:
            t=total[key]
            self.assertEqual(t['eligible'],n)
            self.assertEqual(t['lens4']['hits'],0)
            self.assertEqual(t['lens24']['hits'],z)
            self.assertEqual(t['exhaustive'],z)
    def test_generated_assertions(self):
        records=read('regression-checks.json')
        self.assertEqual(sum(len(r['old']) for r in records.values()),27)
        for d in records.values():
            for k,x in d['old'].items():
                if k not in ['regression','remaining_defect']:
                    self.assertEqual(x,'AssertionError')
                    self.assertEqual(d['fix'][k],'pass')
if __name__=='__main__':unittest.main()

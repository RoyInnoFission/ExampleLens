import unittest,collections,json,csv,math
from examplelens3 import amplify,check,read,design,H
from lens3 import Planner,signature,allocate
from oracles import classify,expected,valid
from evaluate import prepare,SEEDS,V2
class V3(unittest.TestCase):
    def test_locks(self):
        check();self.assertEqual(read(H/'design-lock.json'),design())
    def test_signals(self):
        for x,tag in [([None,2,3],'missing'),([3,2,3],'duplicate'),([5,2,3],'order'),([-5,2,3],'low'),([0,2,3],'zero'),([.25,2,3],'fraction')]:
            self.assertIn(tag,signature([1,2,3],x)[1])
    def test_protocol(self):
        a=Planner([1,2],[[0,2],[1,0]],3)
        j=a.ask()
        with self.assertRaises(RuntimeError):a.ask()
        with self.assertRaises(ValueError):a.tell(1-j,'pass',0)
        a.tell(j,'value',1)
        self.assertIsNone(a.ask())
    def test_duplicates(self):
        with self.assertRaises(ValueError):Planner([1,2],[[1,3],[1,3]],1)
        with self.assertRaises(ValueError):Planner([1,2],[[1,2]],1)
    def test_cost_order(self):
        for seed in SEEDS:
            for kind in ['int','real','nan']:
                xs,_,cost=prepare(seed,'boundary',kind)
                p=Planner(xs[0],xs[1:],0)
                while (j:=p.ask())!=None:p.tell(j,'invalid',None)
                self.assertEqual([cost[j] for j in p.visited],sorted(cost))
                self.assertEqual(len(set(p.visited)),len(cost))
    def test_feedback_changes_schedule(self):
        xs,_,_=prepare(SEEDS[0],'order','nan')
        def trace(v):
            a=Planner(xs[0],xs[1:],0)
            for _ in range(7):
                j=a.ask();a.tell(j,v,[1])
            return a.visited
        self.assertNotEqual(trace('pass'),trace('invalid'))
    def test_pool(self):
        xs,_,_=prepare(SEEDS[0],'order','real')
        agents=[Planner(xs[0],xs[1:],0) for i in range(3)]
        trace=allocate(agents,lambda i,j: ('invalid',None) if i==1 else ('pass',[j]),12)
        self.assertEqual(len(trace),12)
        self.assertTrue(all(1<=len(p.visited)<=8 for p in agents))
        self.assertLess(len(agents[1].visited),len(agents[0].visited))
    def test_cli_matches_all_eligible_traces(self):
        for arm,armdata in read(H/'scores.json').items():
            for i,t in enumerate(armdata['tasks']):
                out=amplify(t['case'],t['seed'],4,False,arm)
                ids=[j for a,j,status in armdata['runs']['v3']['trace'] if i==a]
                case=next(c for c in read(H/'observations.json') if c['key']==t['case'])
                row=next(r for r in case['rows'] if r['arm']==arm and r['i']==t['seed'])
                self.assertEqual([row['inputs'][j+1] for j in ids],[s['input'] for s in out['steps']])
                self.assertEqual(out['result']=='exposed',t['v3'] is not None)
    def test_controls(self):
        self.assertEqual(classify(['ok',1],['ok',9],1),'fixed_fails')
        self.assertEqual(classify(['limit',0],['ok',2],2),'inconclusive')
        self.assertEqual(classify(['ok',1],['ok',0],dict(indices=[0,1])),'both_correct')
        self.assertFalse(valid('unique',[3,1]))
    def test_oracles(self):
        self.assertEqual(expected('index',[None,1,None]),2)
        self.assertEqual(expected('quartiles',[500,468,454,469]),[461,468.5,484.5])
        self.assertEqual(expected('rank',[None,2,2,3]),dict(indices=[1,2]))
        self.assertEqual(expected('threshold',[0,1,2,3]),4)
    def test_budget_failure(self):
        self.assertEqual(amplify('index',1)['result'],'unresolved')
        self.assertEqual(amplify('index',1,6)['result'],'exposed')
        self.assertEqual(amplify('quantiles',0)['result'],'unconfirmed')
    def test_anchors(self):
        cases=read(H/'observations.json')
        self.assertEqual(sum(c['confirmed'] for c in cases),14)
        self.assertEqual(len({c['repo'] for c in cases}),5)
        self.assertEqual(sum(len(c['observations']) for c in cases),2440)
        self.assertEqual(sum(read(H/'recheck.json').values()),167)
    def test_baselines(self):
        d=read(H/'scores.json')
        for k,z in d.items():
            hits=z['summary']
            self.assertEqual(hits['v3']['hits'],10 if k=='fixed_seeds' else 5)
            self.assertEqual(hits['v2']['hits'],12 if k=='fixed_seeds' else 5)
            self.assertEqual(z['runs']['v2']['new'],z['runs']['v3']['new'])
            self.assertEqual(z['runs']['v3']['new'],['index','minimum','rank'])
            self.assertEqual(read(H/'audit.json')[k]['finite_additional'],[])
    def test_v2_reproduction(self):
        past=read(V2/'validation/paired/totals.json')
        for k,r in read(H/'development.json').items():
            self.assertEqual(r['summary']['v2']['hits'],past[k]['lens4']['hits'])
            self.assertEqual(r['summary']['cartesian']['hits'],past[k]['cartesian4']['hits'])
    def test_numeric(self):
        with (H/'numeric.csv').open() as fp:rows=list(csv.DictReader(fp))
        self.assertEqual([sum(bool(r[k]) for r in rows) for k in ['v2','v3','dynamic','round_robin']],[842,843,861,861])
        self.assertEqual([sum(int(r[k]) for r in rows) for k in ['v3_calls','dynamic_calls']],[1534,1801])
if __name__=='__main__':unittest.main()

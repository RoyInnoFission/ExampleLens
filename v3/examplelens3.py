"""Run the frozen adaptive planner on a pinned commit pair, with live or offline calls."""
import argparse,json
from study import design
from evaluate import read,H,prepare,Planner
from lock import check
from oracles import CASES,expected,valid,classify
from invoke import worker

def amplify(key,seed,limit=4,live=False,arm='fixed_seeds'):
    check()
    assert design()==read(H/'design-lock.json')
    case=next(c for c in read(H/'observations.json') if c['key']==key)
    row=next((r for r in case['rows'] if r['arm']==arm and r['i']==seed),None)
    if row is None:raise ValueError('No such input for this case and arm')
    xs,_,costs=prepare(row['seed'],case['rule'],case['kind'])
    def query(i):
        x=xs[i];loc=row['loc'][i]
        if not valid(key,x):return dict(input=x,status='invalid',fix=['invalid',None])
        o=case['observations'][loc]
        if live:
            old=worker(key,'old',[x])[0];new=worker(key,'fix',[x])[0]
            e=expected(key,x)
            real=dict(input=x,expected=e,old=old,fix=new,status=classify(old,new,e))
            if real!=o:raise RuntimeError('Recorded and live executions disagree')
            return real
        return o
    base=query(0)
    result=dict(case=key,mode='live' if live else 'recorded',baseline=base,steps=[],confirmed=case['confirmed'])
    if not row['eligible']:
        result['result']='unconfirmed' if not case['confirmed'] else base['status']
        return result
    p=Planner(xs[0],xs[1:],base['fix'][1])
    for _ in range(limit):
        j=p.ask()
        if j is None:break
        o=query(j+1)  # slot zero holds the unedited input
        assert o['input']==xs[j+1]
        p.tell(j,o['status'],o['fix'][1])
        result['steps'].append(dict(features=sorted(p.features[j][1]),cost=costs[j],**o))
        if p.solved:break
    result['result']='exposed' if p.solved else ('exhausted' if len(p.visited)==len(p.candidates) else 'unresolved')
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('case',choices=list(CASES))
    ap.add_argument('--seed',type=int,default=0)
    ap.add_argument('--arm',choices=['fixed_seeds','parent_inputs'],default='fixed_seeds')
    ap.add_argument('--limit',type=int,default=4)
    ap.add_argument('--live',action='store_true')
    args=ap.parse_args()
    if args.limit<0:ap.error('Use a nonnegative limit')
    try:print(json.dumps(amplify(args.case,args.seed,args.limit,args.live,args.arm),indent=2))
    except ValueError as e:ap.error(str(e))

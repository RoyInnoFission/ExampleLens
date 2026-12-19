"""Replay under a feedback firewall. Only the queried outcome is returned."""
from pathlib import Path
import sys,json,statistics,csv,math,hashlib
from lens3 import Planner,allocate
H=Path(__file__).resolve().parent
V2=H.parent/'v2'
P=V2/'validation'/'paired'
sys.path.insert(0,str(P))
from frozen import prepare,SEEDS,s,np
def read(p):return json.loads(p.read_text(encoding='utf8'))
def dump(p,v):p.write_text(json.dumps(v,indent=1,allow_nan=False),encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,rows):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def orders_for(seed,kind,rule):
    xs,orders,costs=prepare(seed,rule,kind)
    x=np.array(seed,float)
    pairs,letters=s.domain(x)
    pairs=[p for p in pairs if all(i is None or kind=='nan' or (i!=3 and (kind!='int' or letters[i].is_integer())) for i in p)]
    assert len(pairs)==len(costs)
    return xs,orders,costs,pairs

def score(cases,arm):
    tasks=[];visible=set()
    for c in cases:
        for row in c['rows']:
            if row['arm']!=arm or not c['confirmed']:continue
            if row['base'] in ('value','exception'):visible.add(c['key'])
            if not row['eligible']:continue
            seed=row['seed']
            xs,o,cost,pairs=orders_for(seed,c['kind'],c['rule'])
            assert xs==row['inputs']
            obs=c['observations']
            out=[('invalid',None) if j is None else (obs[j]['status'],obs[j]['fix'][1]) for j in row['loc']]
            assert out[0][0]=='pass'
            valid=[j for j,(status,_) in enumerate(out[1:]) if status in ('value','exception')]
            tasks.append(dict(key=c['key'],id=row['i'],xs=xs,orders=o,pairs=pairs,cost=cost,out=out,valid=valid))
    n=len(tasks)
    if not n:return dict(n=0,visible=sorted(visible))
    def execute(i,j):return tasks[i]['out'][j+1]
    def planners(div=True,feedback=True):
        return [Planner(t['xs'][0],t['xs'][1:],t['out'][0][1],div,feedback) for t in tasks]
    def measure(trace):
        hits=[i for i,j,status in trace if status in ('value','exception')]
        bugs={tasks[i]['key'] for i in hits}
        return dict(hits=len(hits),bugs=len(bugs),additional=len(bugs-visible),queries=len(trace),
                    solved=hits,new=sorted(bugs-visible))
    allruns={}
    def keep(name,trace):
        allruns[name]=dict(**measure(trace),trace=trace)
    for key,d,f in [('v3',True,True),('no_feedback',True,False),('no_diversity',False,True),('prior',False,False)]:
        keep(key,allocate(planners(d,f),execute,4*n,4,False))
    keep('dynamic',allocate(planners(),execute,4*n,8,True))
    keep('round_robin',allocate(planners(),execute,4*n,8,False))
    keep('exhaustive',allocate(planners(),execute,sum(len(t['cost']) for t in tasks),100,False))
    for i,j,status in allruns['exhaustive']['trace']:
        if status in ('value','exception'):
            t=tasks[i]
            assert t['cost'][j]==min(t['cost'][k] for k in t['valid'])
    def replay(name,orders,cap):
        done=set();trace=[]
        for turn in range(cap):
            for i,o in enumerate(orders):
                if i in done or turn>=len(o) or len(trace)==4*n:continue
                j=o[turn];status=execute(i,j)[0]
                trace.append((i,j,status))
                if status in ('value','exception'):done.add(i)
        keep(name,trace)
    for name,order in [('v2','lens'),('generic','generic'),('cartesian','cartesian')]:
        for cap in (4,8):replay(name+('_pool' if cap==8 else ''),[t['orders'][order] for t in tasks],cap)
    for seed in range(7219,7249):
        methods=[dict(s.baselines(t['pairs'],seed)) for t in tasks]
        for k in ['random','cost_random','variable','greedy']:
            if k=='greedy':
                orders=[s.greedy(t['pairs'],['finite' if j in t['valid'] else 'same' for j in range(len(t['pairs']))],seed) for t in tasks]
            else:orders=[m[k] for m in methods]
            replay(k+str(seed),orders,4)
            if k=='random':replay('random_pool'+str(seed),orders,8)
    summary={}
    for name,r in allruns.items():
        base=name.rstrip('0123456789') if name[-4:].isdigit() else name
        summary.setdefault(base,[]).append(r)
    summary={k:{f:round(statistics.mean(a[f] for a in rs),5) for f in ['hits','bugs','additional','queries']} for k,rs in summary.items()}
    data=[]
    for i,t in enumerate(tasks):
        r=dict(case=t['key'],seed=t['id'],input=json.dumps(t['xs'][0]),candidates=len(t['cost']),feasible=bool(t['valid']))
        for name in ['v2','cartesian','generic','v3','no_feedback','no_diversity','prior','dynamic','round_robin','exhaustive']:
            steps=[j for a,j,_ in allruns[name]['trace'] if i==a]
            r[name]=len(steps) if i in allruns[name]['solved'] else None
            if name in ('dynamic','v3'):r[name+'_queries']=len(steps)
            if name=='exhaustive' and r[name]:
                r['witness']=t['xs'][steps[-1]+1]
        data.append(r)
    return dict(n=n,visible=sorted(visible),tasks=data,summary=summary,runs=allruns)
def run(cases,dest):
    result={a:score(cases,a) for a in ('fixed_seeds','parent_inputs')}
    for arm,r in result.items():
        print(arm,r['n'],{k:v['hits'] for k,v in r.get('summary',{}).items()})
    dump(dest,result)
    return result
if __name__=='__main__':
    run(read(P/'paired-results.json'),H/'development.json')

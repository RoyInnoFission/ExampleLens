import json,csv,random
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from study import OUT,SEEDS,task,sample,lock
from targets import TASKS
from search import success,scan,plan,domain,make_input,baselines

def paired(rows,key):
    sums=defaultdict(list)
    for r in rows:
        diff=record(r,'lens')[3]-record(r,'random')[3]
        sums[key(r)].append(diff)
    z=np.array([[sum(v),len(v)] for v in sums.values()])
    totals=z[np.random.default_rng(8021).integers(0,len(z),size=(10000,len(z)))].sum(axis=1)
    return np.percentile(totals[:,0]/totals[:,1]*100,[2.5,97.5]).tolist()

def record(r,m):
    a=r['hits'][m]
    return [sum(1 for n,c in a if n and n<=i)/len(a) for i in range(1,5)]

def report(rows):
    assert rows
    methods={}
    for m in rows[0]['hits']:
        hits=[r['hits'][m] for r in rows]
        counts=[sum(bool(n) for n,c in run) for run in zip(*hits)]
        optimal=sum(sum(bool(n) and c==r['minimum'] for n,c in r['hits'][m])/len(r['hits'][m]) for r in rows)
        queries=sum(sum(n or 4 for n,c in h)/len(h) for h in hits)
        curve=np.array([record(r,m) for r in rows]).sum(0)
        methods[m]=dict(curve=curve.round(3).tolist(),success_pct=round(curve[-1]/len(rows)*100,3),
                        optimal=round(optimal,2),span=[min(counts),max(counts)],charged=round(queries,1))
    return dict(n=len(rows),feasible=sum(r["minimum"] is not None for r in rows),methods=methods)

def strict(rows):
    out=Counter()
    for r in rows:
        t=TASKS[r['target']]
        x=make_input(t,r['vector'])
        pairs,_=domain(x)
        valid=[k=='finite' for k in r["kinds"]]
        out['feasible']+=int(any(valid))
        out['lens']+=int(any(valid[i] for i in plan(t,x,pairs)[:4]))
        out['random']+=sum(any(valid[i] for i in dict(baselines(pairs,s))['random'][:4]) for s in SEEDS)/len(SEEDS)
    return dict(out)

def main():
    assert json.loads((OUT/'lock.json').read_text())==lock()
    rows=list(map(json.loads,(OUT/'trials.jsonl').read_text().splitlines()))
    hid=[r for r in rows if r['base']=='same']
    groups=defaultdict(list)
    for r in hid:
        t=TASKS[r['target']]
        for k in [t.api.split('.')[0], "axis" if t.option=="axis" else "vector"]:groups[k].append(r)
    m=dict(baseline=Counter(r["base"] for r in rows),primary=report(hid),finite_only=strict(hid),
           api_ci=paired(hid,lambda r:TASKS[r['target']].api),project_ci=paired(hid,lambda r:r['project']),
           costs=Counter(str(r["minimum"]) for r in hid),subgroups={k:report(v) for k,v in groups.items()},
           exact_queries=sum(r["exact_queries"] for r in hid),seconds=sum(r["oracle_s"] for r in hid),
           selected=Counter(r["kinds"][r["candidate"]] for r in hid if r["candidate"] is not None),
           targets=len({r['target'] for r in hid}),apis=len({TASKS[r['target']].api for r in hid}))
    (OUT/'metrics.json').write_text(json.dumps(m,indent=2))
    with (OUT/'comparison.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow(['stratum','hidden','feasible','method','try1','try2','try3','try4','success_pct','minimal_hits','queries_charged'])
        for k,g in {'all':m['primary'],**m['subgroups']}.items():
            for method,v in g['methods'].items():w.writerow([k,g['n'],g['feasible'],method,*v['curve'],v['success_pct'],v['optimal'],v['charged']])
    with (OUT/'manifest.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow('id project vector file line column target designated alternative base minimum_cost queries'.split())
        for r in rows:
            t=TASKS[r['target']]
            w.writerow([r[k] for k in ('id','project','vector','file','line','column','target')]+[t.left,t.right,r['base'],r.get('minimum'),r.get('exact_queries')])
    print({k:v for k,v in m.items() if k not in ('primary','subgroups')})
    for name,group in m['subgroups'].items():
        print(name,group['n'],group['feasible'],group['methods']['lens']['curve'],group['methods']['random']['curve'])
if __name__=='__main__':main()

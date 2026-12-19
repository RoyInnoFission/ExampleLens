"""Exploratory library transfer and exact shared test selection after full enumeration."""
from pathlib import Path
from collections import Counter
import json,random,itertools
import numpy as np
import bottleneck as bn
from targets import Task
from search import make_input,domain,edit,plan,observe,success,scan,cost,baselines
from study import sample,OUT,SEEDS,lock

def minimal_suite(masks,costs):
    """Retain one lexicographically optimal (number, edits, indices) per union."""
    best={0:(0,0,())}
    universe=0
    for i,m in enumerate(masks):
        universe|=m
        if not m:continue
        for covered,(size,weight,ids) in list(best.items()):
            nxt=covered|m
            v=(size+1,weight+costs[i],ids+(i,))
            if nxt not in best or v<best[nxt]:best[nxt]=v
    return best[universe]

def greedy(masks,costs):
    left=set(range(len(masks)))
    reached=0
    selected=[]
    while left:
        i=min(left,key=lambda k:(-(masks[k]&~reached).bit_count(),costs[k],k))
        if not masks[i]&~reached:break
        reached|=masks[i]
        selected.append(i)
        left.remove(i)
    return selected

def reserve():
    seen=set(tuple(x) for x in json.loads(Path("data/excluded.txt").read_text()))
    seen.update(tuple(r["vector"]) for r in sample())
    pool=[]
    for path in sorted(Path("data").glob("*.json")):
        d=json.loads(path.read_text())
        for v,*_ in d["vectors"]:
            if tuple(v) not in seen:
                pool.append((d["name"],v))
                seen.add(tuple(v))
    random.Random(7081).shuffle(pool)
    assert len(pool)>=120
    return pool[:120]

def main():
    assert bn.__version__=="1.4.2" and lock()==json.loads((OUT/'lock.json').read_text())
    names="nansum nanmean nanstd nanvar nanmin nanmax nanmedian median nanargmin nanargmax rankdata nanrankdata".split()
    funcs=[Task("bottleneck."+nm,"axis",0,1,"axis",lambda x,v,n=nm:getattr(bn,n)(x,axis=v)) for nm in names]
    totals=Counter()
    records=[]
    for project,v in reserve():
        x=make_input(funcs[0],v)
        pairs,letters=domain(x)
        weights=list(map(cost,pairs))
        masks=[0]*len(pairs)
        for i,t in enumerate(funcs):
            if observe(t,x)!='same':
                totals['visible_or_invalid']+=1
                continue
            kinds=[observe(t,edit(x,p,letters)) for p in pairs]
            totals['hidden']+=1
            for j,k in enumerate(kinds):
                if success(k):masks[j]|=1<<i
            n,idx=scan(plan(t,x,pairs),kinds,4)
            totals['lens']+=int(n is not None)
            totals['random']+=sum(scan(dict(baselines(pairs,s))['random'],kinds,4)[0]!=None for s in SEEDS)/len(SEEDS)
            totals['feasible']+=int(any(map(success,kinds)))
        a,b,ids=minimal_suite(masks,weights)
        gd=greedy(masks,weights)
        totals.update(suites=a,edits=b,greedy=len(gd),greedy_edits=sum(weights[k] for k in gd))
        assert (a,b)<=(len(gd),sum(weights[k] for k in gd))
        records.append(dict(project=project,vector=v,masks=masks,optimal=ids,greedy=gd))
    doc=dict(apis=names,totals=totals,records=records)
    (OUT/'transfer.json').write_text(json.dumps(doc,indent=1))
    print(totals)
if __name__=='__main__':main()

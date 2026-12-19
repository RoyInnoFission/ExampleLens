"""Frozen evaluation. Run from the v2 directory. Raw outcomes stay auditable."""
import csv, hashlib, json, random, sys, time, warnings
from functools import lru_cache
from pathlib import Path
import numpy as np
from hypothesis import given, seed, settings, strategies as st, Phase
from targets import TASKS
from search import (amplify, observe, scan, success, make_input, domain, edit, plan, cost,
                    baselines, greedy, evaluate)

OUT=Path('results')
SEEDS=range(7219,7249)
FILES=['study.py','targets.py','search.py','collect.py','protocol.md','data/excluded.txt']
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def lock():
    files=[Path(f) for f in FILES]+sorted(Path('data').glob('*.json'))
    return {str(p.as_posix()):digest(p) for p in files}

def sample():
    seen={tuple(x) for x in json.loads(Path('data/excluded.txt').read_text())}
    projects=[json.loads(p.read_text()) for p in sorted(Path('data').glob('*.json'))]
    assert len(projects)==20
    rows=[]
    # Round robin prevents large projects dominating. No filtering by outcome.
    for i in range(max(len(p["vectors"]) for p in projects)):
        for p in projects:
            if i>=len(p["vectors"]):continue
            v,f,line,col=p["vectors"][i]
            if tuple(v) in seen:continue
            seen.add(tuple(v))
            rows.append(dict(project=p["name"],file=f,line=line,column=col,vector=v))
    rng=random.Random(837102)
    names=sorted(TASKS)*10
    rng.shuffle(names)
    if len(rows)<len(names):raise ValueError(len(rows))
    return [dict(r,id=i,target=k) for i,(r,k) in enumerate(zip(rows,names))]

@lru_cache(None)
def hypothesis_draws(size,run):
    # The generator sees only an index range. With no target feedback, the same
    # sequence can be reused for equal-sized domains until the first success.
    seen=[]
    @seed(run)
    @settings(max_examples=4,phases=(Phase.generate,),database=None,deadline=None)
    @given(st.integers(min_value=0,max_value=size-1))
    def sample_index(i):
        seen.append(i)
    sample_index()
    return tuple(seen)

def task(r):
    t=TASKS[r["target"]]
    x=make_input(t,r["vector"])
    base=observe(t,x)
    r.update(base=base)
    if base!='same':return r
    pairs,letters=domain(x)
    start=time.perf_counter()
    kinds=[observe(t,edit(x,p,letters)) for p in pairs]
    elapsed=time.perf_counter()-start
    opt=min((cost(p) for p,k in zip(pairs,kinds) if success(k)),default=None)
    r.update(kinds=kinds,minimum=opt,oracle_s=elapsed)
    orders={"lens":[plan(t,x,pairs)],"no_semantics":[plan(t,x,pairs,False)],
            "no_layers":[plan(t,x,pairs,True,False)],"lexical":[list(range(len(pairs)))]}
    for s in SEEDS:
        for name,order in baselines(pairs,s):
            orders.setdefault(name,[]).append(order)
        orders.setdefault("local",[]).append(greedy(pairs,kinds,s))
        orders.setdefault("hypothesis",[]).append(hypothesis_draws(len(pairs),s))
    hits={}
    for name,runs in orders.items():
        hits[name]=[[n,cost(pairs[i]) if i is not None else None] for n,i in
                    (scan(order,kinds,4) for order in runs)]
    n,i=scan(orders["lens"][0],kinds,len(kinds))
    r.update(hits=hits,exact_queries=n or len(pairs),candidate=i)
    if i is not None:
        assert cost(pairs[i])==opt
        y=edit(x,pairs[i],letters)
        r["expected"]=encode(evaluate(t,y))
        r["witness"]=encode(y)
    return r

def encode(a):
    if a.ndim==0:
        x=float(a)
        return x if np.isfinite(x) else str(x)
    return [encode(v) for v in a]

def main():
    warnings.simplefilter("ignore",RuntimeWarning)
    warnings.simplefilter("ignore",FutureWarning)
    OUT.mkdir(exist_ok=True)
    file=OUT/'lock.json'
    if sys.argv[1:]==['lock']:
        with file.open('x') as f:json.dump(lock(),f,indent=2)
        print(digest(file))
        return
    if lock()!=json.loads(file.read_text()):raise ValueError("locked source or inputs changed")
    rows=sample()
    with (OUT/'trials.jsonl').open("w",encoding="utf8") as f:
        for i,r in enumerate(rows,1):
            out=task(r)
            f.write(json.dumps(out,allow_nan=False)+'\n')
            if i%100==0:print(i,flush=True);f.flush()
    print(len(rows),"tasks complete")

if __name__=='__main__':main()

"""Unanimity of weighted predictions over a rectangular deletion set."""
from collections import Counter
from functools import lru_cache
def train(target,rows):
    if not target or not rows:raise ValueError('calibration required')
    if any(len(y)!=len(target) for y in rows):raise ValueError('unaligned examples')
    bits=tuple(tuple(int(x is not None and x==y) for x,y in zip(col,target)) for col in rows)
    return bits
@lru_cache(8192)
def losses(bits,family,sample):
    n=len(bits)
    out=[]
    for drop in ([None]+list(range(n)) if family else [None]):
        for i in ([None]+list(range(len(bits[0]))) if sample else [None]):
            w=tuple(0 if drop==j else 1+sum(row)-(row[i] if i is not None else 0) for j,row in enumerate(bits))
            out.append((w,drop,i))
    return out
def margin(bits,answers,winner,family=True,sample=True):
    # For a pairwise margin the most adverse deletion removes the
    # strongest remaining supporter, never an opposing vote.
    if winner is None:return None
    best=None
    for w,_,i in losses(bits,False,sample):
        yes=[j for j,a in enumerate(answers) if a==winner]
        drop=max(yes,key=w.__getitem__) if family else None
        total=sum(w[j] for j in yes if j!=drop)
        opp=Counter()
        for j,a in enumerate(answers):
            if a is not None and a!=winner:opp[a]+=w[j]
        gap=total-max(opp.values(),default=0)
        if best is None or gap<best[0]:best=(gap,drop,i)
    return best
def decide(bits,answers):
    if len(bits)!=len(answers):raise ValueError('peer count')
    w=[1+sum(b) for b in bits]
    c=Counter();majority=Counter()
    for j,a in enumerate(answers):
        if a is not None:
            c[a]+=w[j];majority[a]+=1
    def top(ct):return max(ct,key=ct.get,default=None)
    v=top(c)
    exact=[a for b,a in zip(bits,answers) if all(b)]
    strict=exact[0] if exact and len(set(exact))==1 else None
    best=answers[max(range(len(bits)),key=w.__getitem__)]
    r={'v7_exact':strict,'v7_best':best,'majority':top(majority),'weighted':v}
    for m,f,s in [('omit_peer',True,False),('omit_example',False,True),('v8',True,True)]:
        r[m]=v if v is not None and margin(bits,answers,v,f,s)[0]>0 else None
    return r
def infer(target,calibrations,observations):
    if set(calibrations)!=set(observations):raise ValueError('peer family mismatch')
    names=sorted(calibrations)
    b=train(target,[calibrations[n] for n in names])
    forecasts=[]
    for xs in zip(*(observations[n] for n in names),strict=True):
        r=decide(b,xs)
        forecasts.append(dict(expected=r['v8'],certificate=margin(b,xs,r['weighted']),weighted=r['weighted']))
    return dict(families=names,weights=[1+sum(x) for x in b],forecasts=forecasts)
if __name__=='__main__':
    import sys,json
    from pathlib import Path
    data=json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(infer(**data),ensure_ascii=True,indent=2))

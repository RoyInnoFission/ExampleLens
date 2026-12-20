"""Exact selection for the number of robustly answerable rule × probe cells."""
from distance11 import *
def cells(a,b):
    # Build one bit per challenge, then reuse it for both endpoints.
    return int.from_bytes(bytes(u!=v for u,v in zip(a,b)),'little')
def maximize(views):
    import numpy as np
    v=vectors(views);m=len(v[0])-16
    if any(len(p)!=m+16 for p in v):raise ValueError("unaligned vectors")
    masks={};mass=Counter();base=0
    for i,j in itertools.combinations(range(len(v)),2):
        a,b=v[i],v[j]
        mask=sum(1<<k for k in range(16) if a[k]!=b[k])
        if mask.bit_count()>10:continue # 8 of 16 cannot omit more than 8
        different=cells(a[16:],b[16:])
        if not different:continue
        pair=(different<<(8*m*i))|(different<<(8*m*j))
        if mask.bit_count()<=2:base|=pair
        else:
            mass[mask]+=different.bit_count()
            masks[mask]=masks.get(mask,0)|pair
    combos=list(itertools.combinations(range(16),8))
    cm=np.array([sum(1<<i for i in c) for c in combos],dtype=np.int32)
    bits=np.array([i.bit_count() for i in range(65536)],dtype=np.int32)
    # Group subsets by which condition masks remain exposed. Bitwise unions remove double counting.
    ids=[0]*len(combos);secondary=np.zeros(len(combos),dtype=np.int64)
    pieces=[]
    for k,cell in masks.items():
        bad=bits[cm&k]<3
        secondary+=bad*mass[k]
        cell&=~base
        if not cell:continue
        tag=1<<len(pieces);pieces.append(cell)
        for i in np.nonzero(bad)[0]:ids[i]|=tag
    def loss(code):
        cur=0
        while code:
            b=code&-code;code^=b
            cur|=pieces[b.bit_length()-1]
        return cur.bit_count()+base.bit_count()
    losses={c:loss(c) for c in set(ids)}
    scores=[m*len(v)-losses[c] for c in ids]
    best=min(range(len(ids)),key=lambda i:(-scores[i],secondary[i],i))
    def score(ix):return scores[combos.index(tuple(sorted(ix)))]
    pair,prev=design(views)
    return dict(indices=list(combos[best]),possible=len(v)*m,guaranteed=scores[best],first=scores[0],
        median=statistics.median(scores),worst=min(scores),pair=score(pair),pair_indices=pair,
        optimal_ties=scores.count(scores[best]),choices=len(combos),signatures=len(v),
        common_backends=all(set(t.values())==set(v) for t in views))
def predict(views,indices,y,test):
    known={i:y[i] for i in indices}
    r=solve(views,known,test)
    vv=vectors(views)
    code=[q for q in vv if sum(q[i]!=a for i,a in known.items())<=1]
    r['protected']=[consensus(code,j) for j in test]
    return r
if __name__=='__main__':
    from operators11 import columns
    for name,kind in [('transfer-bank','date'),('bank','date'),('bank','stats')]:
        obj=read(name+'.json')
        b=obj.get(kind,obj)
        v=[columns(b['pool']+b['challenge'],kind,i) for i in (0,1)]
        result=maximize(v)
        print(name,kind,result,flush=True)
        save(name+'-'+kind+'-optimal.json',result)

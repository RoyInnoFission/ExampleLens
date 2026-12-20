"""Choose a short code for the outputs, with protection against one label error."""
from lens11 import *
def vectors(views):
    return list(dict.fromkeys(p for view in views for p in view.values()))
def design(views):
    # Compress pairs that are distinguishable at the same examples.
    import numpy as np
    weights=Counter()
    for p,q in itertools.combinations(vectors(views),2):
        mask=sum(1<<i for i in range(16) if p[i]!=q[i])
        weights[mask]+=sum(x!=y for x,y in zip(p[16:],q[16:]))
    combos=list(itertools.combinations(range(16),8))
    masks=np.array([sum(1<<i for i in r) for r in combos],dtype=np.int64)
    bits=np.array([i.bit_count() for i in range(1<<16)],dtype=np.int64)
    exposed=np.zeros(len(masks),dtype=np.int64);deficit=exposed.copy()
    for m,w in weights.items():
        d=bits[masks&m]
        exposed+=w*(d<=2);deficit+=w*np.maximum(0,3-d)
    i=int(np.lexsort((np.arange(len(masks)),deficit,exposed))[0])
    return list(combos[i]),dict(unprotected=int(exposed[i]),first=int(exposed[0]),worst=int(exposed.max()),total=sum(weights.values()),
        designs=len(masks),compressed=len(weights),vectors=len(vectors(views)))
def closest(views,known,test):
    v=vectors(views);e=[sum(p[i]!=y for i,y in known.items()) for p in v]
    win=min(e)
    vs=[p for p,c in zip(v,e) if c==win]
    return dict(nearest_rule=[vs[0][j] for j in test],tied_nearest=[consensus(vs,j) for j in test])
def solve(views,known,test):
    return {**infer(views,known,test),**closest(views,known,test)}

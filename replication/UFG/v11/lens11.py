"""Disagreement scheduling and deletion-stable, cross-backend prediction."""
from common import *
def schedule(pool,get_label,signatures,budget=8):
    """Discourage responses determined by just one example. No operation ID is visible."""
    selected={}
    for step in range(budget):
        zero=[];one=[]
        for p in signatures:
            e=sum(p[i]!=y for i,y in selected.items())
            if e==0:zero.append(p)
            if e==1:one.append(p)
        def score(i):
            h=Counter(p[i] for p in zero);g=Counter(p[i] for p in one)
            split=len(zero)**2-sum(t*t for t in h.values())
            near=len(zero)*len(one)-sum(t*g[y] for y,t in h.items())
            distance=min((sum(abs(a-b)/(1+abs(a)+abs(b)) for a,b in zip(pool[i],pool[j])) for j in selected),default=0)
            return 2*split+near,split,distance,-i
        j=max((j for j in range(len(pool)) if j not in selected),key=score)
        selected[j]=get_label(j)
    return selected
def signatures(table,known):
    return {v:sum(v[i]!=y for i,y in known.items()) for v in dict.fromkeys(table.values())}
def consensus(items,j):
    answers={x[j] for x in items}
    return next(iter(answers)) if len(answers)==1 else None
def infer(views,known,test):
    banks=[signatures(t,known) for t in views]
    exact=[[v for v,e in b.items() if not e] for b in banks]
    near=[v for b in banks for v,e in b.items() if e<=1]
    usable=all(any(e<=1 for e in b.values()) for b in banks)
    plain=[v for vs in exact for v in vs]
    def project(vs):return [consensus(vs,j) for j in test]
    return dict(el11=project(near) if usable else [None]*len(test),
        fit_union=project(plain),two_exact=project(plain) if all(exact) else [None]*len(test),
        standard=project(exact[0]),scientific=project(exact[1]),
        simplest=list(plain[0][test[0]:]) if plain else [None]*len(test))
def order(xs,test,known,views,pred):
    """Compute a greedy, nested prefix using distinct disagreement sets."""
    sets={}
    for view in views:
        for p,e in signatures(view,known).items():
            if not 1<=e<=4:continue
            mask=tuple(j for j,t in enumerate(test) if pred[j] is not None and p[t]!=pred[j])
            if mask:sets[mask]=max(sets.get(mask,0),5-e)
    left=list(range(len(test)));top=[]
    while len(top)<min(12,len(test)):
        def utility(j):
            d=min(sum(abs(a-b)/(1+abs(a)+abs(b)) for a,b in zip(xs[test[j]],xs[i])) for i in [*known,*[test[k] for k in top]])
            return pred[j]!=None,sum(w for m,w in sets.items() if j in m),d,-j
        j=max(left,key=utility);top.append(j);left.remove(j)
        sets={m:w for m,w in sets.items() if j not in m}
    return top+left

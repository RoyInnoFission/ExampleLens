"""Bounded test amplification. Planning uses only the input and parameter family."""
import itertools, math, random
import numpy as np
from targets import contrast, evaluate

def make_input(t,v):
    x=np.array(v,float)
    if t.option!="axis":return x
    # Symmetric cyclic lift. Positions (0,1) and (1,0) initially agree.
    return x[np.add.outer(np.arange(x.size),np.arange(x.size)) % x.size]

def slots(x):
    return [1,len(x)] if x.ndim==2 else [0,1]

def domain(x):
    s=float(np.max(np.abs(x)))+2.
    positions=slots(x)
    # Shared alphabet for all methods. Last candidate includes a missing value.
    letters=[0.,s,-s,float("nan"),float(x.flat[-1]),0.25]
    options=[]
    for pos in positions:
        options.append([None]+[i for i,a in enumerate(letters)
                                if x.flat[pos]!=a and a not in letters[:i]])
    return [(i,j) for i,j in itertools.product(*options) if (i,j)!=(None,None)],letters

def edit(x,pair,letters):
    y=x.copy()
    for pos,i in zip(slots(x),pair):
        if i is not None:y.flat[pos]=letters[i]
    return y

def cost(pair):
    return sum(i is not None for i in pair)

ORDER={
    "missing":(3,0,1,2,4,5),"missing_axis":(3,0,1,2,4,5),
    "ties":(4,0,1,2,5,3),"threshold":(5,0,1,2,4,3),"decimal":(5,0,1,2,4,3),
    "order":(2,1,0,4,5,3),"boundary":(1,2,0,5,4,3),
    "axis":(1,2,0,4,5,3),"matrix":(1,2,0,4,5,3),"dispersion":(1,2,0,4,5,3)
}

def plan(t,x,pairs,semantic=True,layered=True):
    order=ORDER[t.rule] if semantic else tuple(range(6))
    if semantic and t.option=="axis":
        func=t.api.split(".")[-1]
        if func in {"min","amin","nanmin","argmin","nanargmin","idxmin","tmin"}:order=(2,1,0,4,5,3)
        if func in {"all","prod","nanprod","count_nonzero"}:order=(0,1,2,4,5,3)
        if func=="any":order=(3,0,1,2,4,5)
    def priority(i):
        p=pairs[i]
        ranks=[order.index(a) for a in p if a is not None]
        return (cost(p) if layered else 0,min(ranks),p[0] is None,max(ranks),i)
    return sorted(range(len(pairs)),key=priority)

def observe(t,x):
    try:
        a=evaluate(t,x)
        b=evaluate(t,x,True)
        if a.size==0 or b.size==0:return "invalid"
        return contrast(a,b)
    except (ValueError,TypeError,OverflowError,FloatingPointError,IndexError,ZeroDivisionError):
        return "invalid"

def success(kind):
    return kind in ("finite","special","shape")

def scan(order,kinds,limit):
    for trial,i in enumerate(order[:limit],1):
        if success(kinds[i]):return trial,i
    return None,None

def amplify(t,x,limit=None):
    """Return a checked result. A budget miss never certifies equivalence."""
    origin=observe(t,x)
    if origin!='same':return origin,x,0,0
    pairs,letters=domain(x)
    schedule=plan(t,x,pairs)
    count=0
    for i in schedule:
        if limit is not None and count>=limit:return 'unresolved',None,count,None
        y=edit(x,pairs[i],letters)
        count+=1
        kind=observe(t,y)
        if success(kind):return kind,y,count,cost(pairs[i])
    return 'exhausted',None,count,None

def baselines(pairs,seed):
    rng=random.Random(seed)
    ids=list(range(len(pairs)))
    rng.shuffle(ids)
    yield "random",ids
    yield "cost_random",sorted(ids,key=lambda i:cost(pairs[i]))
    # Weighted draws without replacement. Prefer zero edits with changing intensity.
    pool=list(range(len(pairs)))
    choices=[]
    for q in (.1,.3,.7,.9):
        if not pool:break
        weights=[math.prod(q if j==0 else (1-q)/5 for j in pairs[i] if j is not None) for i in pool]
        pick=rng.choices(pool,weights=weights,k=1)[0]
        choices.append(pick)
        pool.remove(pick)
    yield "variable",choices

def greedy(pairs,kinds,seed):
    """Local mutation search. Try a random one-cell parent then fresh neighbours."""
    rng=random.Random(seed)
    todo=set(range(len(pairs)))
    current=rng.choice([i for i,p in enumerate(pairs) if cost(p)==1])
    order=[]
    while todo and len(order)<4:
        order.append(current)
        todo.remove(current)
        if success(kinds[current]) or not todo:break
        neighbors=[i for i in sorted(todo) if sum(a!=b for a,b in zip(pairs[current],pairs[i]))==1]
        current=rng.choice(neighbors or sorted(todo))
    return order

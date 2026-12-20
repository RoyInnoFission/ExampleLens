"""Bounded synthesis of executable scalar rules and certified fault witnesses."""
from collections import Counter,defaultdict
from math import gcd,prod,isqrt
from itertools import combinations
from hashlib import sha256
from functools import lru_cache
def seed(s):return sha256(str(s).encode()).hexdigest()
def token(x):return tuple(map(int,x.split()))
def vectors(xs):
    n=len(xs[0])
    cols=list(zip(*xs))
    seq=[tuple(sorted(x)) for x in xs]
    def emit(name,fun,cost=2):
        return name,tuple(fun(x) for x in xs),cost
    for i in range(min(n,5)):yield 'x'+str(i),cols[i],1
    yield from [emit('last',lambda x:x[-1],1),emit('sum',sum),emit('lo',min),emit('hi',max),
        emit('width',lambda x:max(x)-min(x)),emit('distinct',lambda x:len(set(x))),
        emit('ones',lambda x:x.count(1)),emit('zeros',lambda x:x.count(0)),emit('odd',lambda x:sum(z%2 for z in x)),
        emit('even',lambda x:sum(z%2==0 for z in x)),emit('positive',lambda x:sum(z>0 for z in x)),
        emit('gcd',lambda x:gcd(*x)),emit('squares',lambda x:sum(a*a for a in x),3),
        emit('median',lambda x:sorted(x)[len(x)//2]),emit('middle',lambda x:sorted(x)[(len(x)-1)//2]),
        emit('total_abs',lambda x:sum(map(abs,x))),emit('floor_mean',lambda x:sum(x)//len(x)),
        emit('ceil_mean',lambda x:-(-sum(x)//len(x))),emit('length',len,1)]
    if n>1:
        yield emit('tail_sum',lambda x:sum(x[1:]))
        yield emit('tail_max',lambda x:max(x[1:]))
        yield emit('tail_min',lambda x:min(x[1:]))
        yield emit('tail_distinct',lambda x:len(set(x[1:])))
        yield emit('tail_above',lambda x:sum(z>=x[1] for z in x[2:]))
        yield emit('tail_larger',lambda x:sum(z>x[1] for z in x[2:]))
        yield emit('tail_median',lambda x:sorted(x[1:])[len(x[1:])//2])
        yield emit('adjacent',lambda x:sum(abs(u-v) for u,v in zip(x[1:],x[2:])),3)
        yield emit('pairs',lambda x:sum(z*(z-1)//2 for z in Counter(x[1:]).values()),3)
        yield emit('sum-minus-max',lambda x:sum(x)-max(x))
        yield emit('sum-minus-min',lambda x:sum(x)-min(x))
        yield emit('alternating',lambda x:sum((-1)**i*v for i,v in enumerate(sorted(x[1:],reverse=True))),3)
        yield emit('duplicates',lambda x:len(x[1:])-len(set(x[1:])))
    if max(map(len,xs))<=6:yield emit('product',prod)
def rules(xs):
    saved={}
    def insert(name,arr,c):
        if arr not in saved or saved[arr][0]>c:saved[arr]=(c,name)
    for name,arr,c in vectors(xs):insert(name,arr,c)
    for v in (-1,0,1,2,3,4,5,6,7,8,9,10,12,24,30,60,100,360,1000):
        insert(str(v),(v,)*len(xs),1)
    leaves=[(a,c,n) for a,(c,n) in saved.items() if len(set(a))>1 and c<=2]
    for a,c,n in leaves:
        for op,f in [('abs',abs),('neg',lambda x:-x),('square',lambda x:x*x),('root',lambda x:isqrt(abs(x))),
             ('tri',lambda x:x*(x+1)//2),('choose2',lambda x:x*(x-1)//2),
             ('digits',lambda x:len(str(abs(x)))),('digit_sum',lambda x:sum(map(int,str(abs(x))))) ]:
            insert(op+'('+n+')',tuple(map(f,a)),c+1)
        if c==1 or n in ('width','sum','tail_sum','lo','hi','tail_min','tail_max'):
            for k in [1,2,3,4,5,7,10,12,24,60,100,1000]:
                for op,f in [('+',lambda v:v+k),('-',lambda v:v-k),('*',lambda v:v*k),('//',lambda v:v//k),
                              ('ceil',lambda v:-(-v//k)),('%',lambda v:v%k),('r-',lambda v:k-v)]:
                    insert(f'{op}({n},{k})',tuple(map(f,a)),c+2)
    for (a,c,n),(b,d,m) in combinations(leaves,2):
        if c+d>3:continue
        for op,f in [('+',lambda x,y:x+y),('*',lambda x,y:x*y),('dist',lambda x,y:abs(x-y)),
            ('max',max),('min',min),('gcd',gcd),('half',lambda x,y:(x+y)//2),('avgup',lambda x,y:(x+y+1)//2),
            ('lcm',lambda x,y:abs(x*y)//max(gcd(x,y),1))]:
            insert(f'{op}({n},{m})',tuple(map(f,a,b)),c+d+1)
        for u,v,l,r in [(a,b,n,m),(b,a,m,n)]:
            insert(f'-({l},{r})',tuple(x-y for x,y in zip(u,v)),c+d+1)
            if all(v):
                for op,f in [('//',lambda x,y:x//y),('ceil',lambda x,y:-(-x//y)),('%',lambda x,y:x%y)]:
                    insert(f'{op}({l},{r})',tuple(map(f,u,v)),c+d+1)
    return saved
def space(xs,labels):
    table=rules(xs)
    base={tuple(map(str,x)):(cost,name) for x,(cost,name) in table.items()}
    for v in labels:base.setdefault((v,)*len(xs),(2,'constant'))
    if len(labels)==2:
        a,b=sorted(labels)
        def insert(key,n,c):
            inv=tuple(not z for z in key)
            for vals,t in [(key,''),(inv,'!')]:
                out=tuple(a if z else b for z in vals)
                if out not in base or base[out][0]>c:base[out]=(c,t+n)
        for x,(c,n) in table.items():
            if c<=4:
                for op,f in [('zero',lambda z:z==0),('even',lambda z:z%2==0),('pos',lambda z:z>0),('one',lambda z:z==1)]:
                    insert(tuple(map(f,x)),op+'('+n+')',c+1)
        leaves=[(x,n) for x,(c,n) in table.items() if c<=2 and len(set(x))>1]
        for (x,n),(y,m) in combinations(leaves,2):
            for op,f in [('eq',lambda x,y:x==y),('lt',lambda x,y:x<y),('gt',lambda x,y:x>y),
                         ('div',lambda x,y:y!=0 and x%y==0),('rdiv',lambda x,y:x!=0 and y%x==0)]:
                insert(tuple(map(f,x,y)),op+'('+n+','+m+')',4)
    return base
def shape_dist(a,b):
    return abs(len(a)-len(b))+sum((x!=y)+abs(x-y)/(1+abs(x)+abs(y)) for x,y in zip(a,b))/max(len(a),len(b))
def calibrate(xs,pool,oracle,active=True):
    # The callback holds the calibration labels and accepts one index at a time.
    assert len(pool)>=8
    known={};query=[]
    def ask(i):
        assert i in pool and i not in known
        known[i]=oracle(i);query.append(i)
    ask(pool[0]);ask(max(pool[1:],key=lambda i:shape_dist(xs[i],xs[pool[0]])))
    prev=None
    while True:
        labs=set(known.values())
        if labs!=prev:
            allrules=space(xs,labs);prev=labs
        good=[p for p in allrules if all(p[j]==y for j,y in known.items())]
        if len(known)==8:break
        def utility(i):
            hist=Counter(p[i] for p in good)
            splits=len(good)**2-sum(v*v for v in hist.values())
            return (splits,min(shape_dist(xs[i],xs[j]) for j in known))
        remaining=[i for i in pool if i not in known]
        ask(max(remaining,key=utility) if active else remaining[0])
    return known,good,allrules
def choose(xs,known,good,table,challenge):
    """Group near-miss rules by counterexample signature. Greedily cover these signatures."""
    safe={j:good[0][j] for j in challenge if good and len({p[j] for p in good})==1}
    masks=defaultdict(int)
    for p,(c,n) in table.items():
        err=sum(p[i]!=v for i,v in known.items())
        if err<1 or err>4:continue
        mask=tuple(j for j,y in safe.items() if p[j]!=y)
        if mask:masks[mask]=max(masks[mask],max(1,12-err-c))
    return cover(challenge,xs,known,safe,masks),safe,masks
def cover(challenge,xs,known,safe,masks):
    remain=dict(masks);order=[]
    while len(order)<len(challenge):
        def score(i):
            gap=min(shape_dist(xs[i],xs[j]) for j in [*known,*order])
            return i in safe,sum(v for k,v in remain.items() if i in k),gap,-i
        best=max((i for i in challenge if i not in order),key=score)
        order.append(best);remain={k:v for k,v in remain.items() if best not in k}
    return order

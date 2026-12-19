"""Online test amplification on an explicit candidate domain, Python 3.12.

ask() never sees a target, patch, expected result, candidate outcome or future
execution. tell() accepts one completed query. Null in a numeric input is NaN.
"""
from dataclasses import dataclass, field
from collections import Counter
from math import sqrt

def shape(y):
    if isinstance(y,(list,tuple)):
        return (len(y),tuple(shape(z) for z in y))
    if isinstance(y,dict):
        return tuple((k,shape(v)) for k,v in sorted(y.items()))
    return type(y).__name__

def relation(a,b):
    if a is None or b is None:return None
    return int(a>b)-int(a<b)

def signature(x,y):
    changed=tuple(i for i,(u,v) in enumerate(zip(x,y,strict=True)) if u!=v)
    tags=set()
    for i in changed:
        v=y[i]
        if v is None:tags.add('missing');continue
        if v==0:tags.add('zero')
        if y.count(v)>1:tags.add('duplicate')
        if abs(v)>max(abs(z) for z in x if z!=None):tags.add('high' if v>0 else 'low')
        if v!=int(v):tags.add('fraction')
    if any(relation(a,b)*relation(c,d)<0 for a,b,c,d in zip(x,x[1:],y,y[1:]) if None not in (a,b,c,d)):
        tags.add('order')
    return changed,frozenset(tags or ['other'])

@dataclass
class Planner:
    seed:list
    candidates:list
    baseline:object
    diverse:bool=True
    feedback:bool=True
    visited:list=field(default_factory=list,init=False)
    pending:object=field(default=None,init=False)
    reward:float=field(default=0.,init=False)
    solved:bool=field(default=False,init=False)

    def __post_init__(self):
        self.features=[signature(self.seed,y) for y in self.candidates]
        if any(not pos for pos,_ in self.features) or len({tuple(y) for y in self.candidates})!=len(self.candidates):
            raise ValueError('duplicate or identity candidate')
        self.uses=Counter()
        self.utility=Counter()
        self.positions=Counter()
        self.outputs=[self.baseline]
        self.seen=set()
    def score(self,j):
        pos,tags=self.features[j]
        # Each feature can earn exploration credit only while uncovered.
        prior={'missing':4.2,'duplicate':4,'zero':3.5,'order':2.6,'low':2.2,
               'high':2.1,'fraction':1.8,'other':1}
        if len(set(self.seed))==1:prior['zero']=4.1
        if None in self.seed:prior['missing']=1.5
        rank=max(prior[t] for t in tags)
        fresh=sum(1 for t in tags if not self.uses[t])
        explore=(2.4*bool(fresh)+0.22*fresh-0.32*sum(self.positions[i] for i in pos)) if self.diverse else 0
        exploit=sum(self.utility[t]/(1+self.uses[t]) for t in tags)/len(tags) if self.feedback else 0
        # A cost layer is a hard constraint. Feature selection only breaks ties.
        return (-len(pos),rank+explore+2.6*exploit,-pos[0],-j)
    def ask(self):
        if self.pending!=None:raise RuntimeError('unreported query')
        if self.solved or len(self.visited)==len(self.candidates):return None
        self.pending=max((j for j in range(len(self.candidates)) if j not in self.seen),key=self.score)
        return self.pending
    def tell(self,j,status,output):
        if self.pending is None or j!=self.pending:raise ValueError('out-of-order feedback')
        self.pending=None
        pos,tags=self.features[j]
        self.solved=status in ('value','exception')
        if self.solved:r=1.
        elif status!='pass':r=-2.
        elif output in self.outputs:r=-0.5
        elif shape(output)!=shape(self.baseline):r=1.4
        else:r=0.55
        if status=='pass':self.outputs.append(output)
        self.seen.add(j)
        self.visited.append(j)
        self.positions.update(pos)
        for tag in tags:
            self.uses[tag]+=1
            self.utility[tag]+=r
        self.reward+=r
    def priority(self):
        n=len(self.visited)
        if not n:return float('inf')
        return (self.reward/n if self.feedback else 0)+3/sqrt(n)

def allocate(agents,execute,budget,cap=8,dynamic=True):
    """execute(task, candidate) returns (status, observed fixed return).
    Ties use input order. Unused budget of solved tasks is immediately reusable.
    """
    trace=[]
    for _ in range(budget):
        active=[i for i,a in enumerate(agents) if not a.solved and len(a.visited)<min(cap,len(a.candidates))]
        if not active:break
        i=max(active,key=lambda i:agents[i].priority() if dynamic else -len(agents[i].visited))
        agent=agents[i]
        j=agent.ask()
        status,output=execute(i,j)
        agent.tell(j,status,output)
        trace.append((i,j,status))
    return trace

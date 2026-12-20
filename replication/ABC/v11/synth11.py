"""Exploratory unlabeled input synthesis. No release access. No task labels during search."""
from common import *
from rounding import engine,dec,frac
from protected import cells
from functools import lru_cache

def grid():
    return [(s*(100*q+r),4,2) for s in [-1,1] for q in (112,113,214,215,320,321) for r in range(100)]

def synthesize(inputs,tests,budget=8,criterion='cells'):
    if set(inputs)&set(tests) or len(set(inputs))!=len(inputs):raise ValueError('inputs must be disjoint')
    vs=engine(inputs+tests,frac)
    if vs!=engine(inputs+tests,dec):raise ValueError('engines disagree')
    v=list(dict.fromkeys(vs.values()));n=len(inputs);m=len(tests)
    # Replace each input by the partition it induces on the rule signatures.
    groups=defaultdict(list)
    for i,t in enumerate(inputs):
        d={}
        key=tuple(d.setdefault(p[i],len(d)) for p in v)
        groups[key].append(t)
    patterns=list(groups)
    # Group pairs with identical separation behaviour.
    loss=Counter();impacts={}
    for i,j in itertools.combinations(range(len(v)),2):
        dif=cells(v[i][n:],v[j][n:])
        if not dif:continue
        key=tuple(k for k,p in enumerate(patterns) if p[i]!=p[j])
        loss[key]+=dif.bit_count()
        impacts[key]=impacts.get(key,0)|(dif<<(8*i*m))|(dif<<(8*j*m))
    @lru_cache(None)
    def score(sel):
        count=Counter(sel);blocked=debt=weight=0
        for k,w in loss.items():
            d=sum(count[t] for t in k)
            if d<3:
                blocked|=impacts[k];debt+=(3-d)*w;weight+=w
        protected=len(v)*m-blocked.bit_count()
        return (protected,-weight,-debt) if criterion=='cells' else (-weight,-debt,protected)
    def expand(s):
        for k,p in enumerate(patterns):
            if s.count(k)<len(groups[p]):yield tuple(sorted(s+(k,)))
    def best(choices):return max(sorted(set(choices)),key=score)
    s=()
    for _ in range(budget):s=best(expand(s))
    swaps=0
    while True:
        t=best(t for i in range(budget) for t in expand(s[:i]+s[i+1:]))
        if score(t)<=score(s):break
        s=t;swaps+=1
    return dict(chosen=[list(z) for i,c in sorted(Counter(s).items()) for z in groups[patterns[i]][:c]],
        objective=score(s)[0 if criterion=='cells' else 2],patterns=len(groups),signatures=len(v),
        swaps=swaps,evaluations=score.cache_info().currsize)

if __name__=='__main__':
    b=read('decimal-bank.json')
    output={}
    for criterion in ['cells','pairs']:
        for k in [8,9]:
            r=synthesize(grid(),list(map(tuple,b['challenge'])),k,criterion)
            print(criterion,k,r,flush=True)
            output[criterion+str(k)]=r
    save('synthesis.json',output)

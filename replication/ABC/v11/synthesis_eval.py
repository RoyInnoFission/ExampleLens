"""Exploration after the locked studies. Independently evaluate every one-error transcript."""
from common import *
from rounding import engine,frac,reference,modes
from synth11 import synthesize,grid
from robustness import neighbourhood
def evaluate():
    b=read('decimal-bank.json');ts=b['challenge']
    assert not set(grid())&set(map(tuple,b['pool']+ts))
    hits={w['index'] for w in read('money-changes.json') if w['change']=='repair'}
    plans=read('synthesis.json')
    for k in [12,16,18]:
        plans['cells'+str(k)]=synthesize(grid(),list(map(tuple,ts)),k)
    save('synthesis-expanded.json',plans)
    out=[]
    for name,plan in plans.items():
        ix=plan['chosen'];k=len(ix)
        # Weight the 45 signatures defined on the complete generation grid.
        # Several double-rounding rules coincide on a particular subset.
        v=list(engine(ix+ts,frac).values())
        assert len(v)==45
        objective=0
        for p in v:
            exposed=set()
            for q in v:
                if q!=p and sum(a!=b for a,b in zip(p[:k],q[:k]))<=2:
                    exposed.update(i for i,(a,b) in enumerate(zip(p[k:],q[k:])) if a!=b)
            objective+=len(ts)-len(exposed)
        assert objective==plan['objective']
        for mode in modes:
            y=tuple(reference(x,mode) for x in ix+ts)
            assert y in v
            always=set(range(len(ts)));seen={}
            for num,obs in enumerate(neighbourhood(v,range(k),y[:k]),1):
                survivors=tuple(j for j,p in enumerate(v) if sum(a!=b for a,b in zip(obs,p))<=1)
                assert v.index(y) in survivors
                if survivors not in seen:
                    seen[survivors]={i for i,u in enumerate(y[k:]) if all(v[j][k+i]==u for j in survivors)}
                always&=seen[survivors]
                if num==1:clean=len(always)
            out.append(dict(design=name,mode=mode,n=len(ts),objective=objective,clean=clean,always=len(always),patterns=num,
                repair_always=len(hits&always) if mode=='HALF_UP' else 0))
        print(name,objective,*[sum(r[key] for r in out if r['design']==name) for key in ('clean','always','repair_always')],flush=True)
    write('synthesis-stress.csv',out)
if __name__=='__main__':evaluate()

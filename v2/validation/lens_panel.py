"""Exploratory transfer to typed wrappers. Do not change the locked numerical study."""
from panel import ROOT,OUT,MUTANTS,mutation,sha
import itertools,sys,json,random
from types import SimpleNamespace
import subjects
sys.path.insert(0,str(ROOT.parent))
from search import cost,plan,domain,edit
import numpy as np

def inputs(k,opt):
    if k=='thefuzz':
        x=('ab','ab')
        alphabet=['a b','ab!','AB','aéb','a','']
        pairs=[p for p in itertools.product([None,*range(6)],repeat=2) if any(v!=None for v in p)]
        args=[tuple(a if i is None else alphabet[i] for a,i in zip(x,p)) for p in pairs]
        rule='missing' if opt=='force_ascii' else 'order'
    else:
        x=np.ones(3)
        pairs,alphabet=domain(x)
        pairs=[p for p in pairs if all(i is None or float(alphabet[i]).is_integer() for i in p)]
        args=[tuple(map(int,edit(x,p,alphabet))) for p in pairs]
        x=tuple(map(int,x))
        rule={'reverse':'order','strict':'ties'}.get(opt,'boundary')
    return x,pairs,args,rule

def diff(i,fn,args):
    expected=fn(*args)
    with mutation(i):observed=fn(*args)
    assert type(fn(*args))==type(expected) and fn(*args)==expected
    return expected,observed

def main():
    records=[]
    tests=['import subjects','']
    for i,(k,f,opt,v) in enumerate(MUTANTS):
        fn=getattr(subjects,f)
        x,pairs,args,rule=inputs(k,opt)
        t=SimpleNamespace(api=f,option=opt,rule=rule)
        a,b=diff(i,fn,x)
        values=[diff(i,fn,y) for y in args]
        ok=[a!=b for a,b in values]
        def find(order):
            if a!=b:return 0
            return next((n for n,j in enumerate(order[:4],1) if ok[j]),None)
        schedule=plan(t,x,pairs)
        hit=find(schedule)
        chosen=x if hit==0 else args[schedule[hit-1]] if hit else None
        if chosen:
            tests.extend([f'def test_default_{i}():',f'    assert subjects.{f}{chosen!r} == {fn(*chosen)!r}',''])
        mincost=0 if a!=b else min((cost(p) for p,o in zip(pairs,ok) if o),default=None)
        if chosen:assert sum(a!=b for a,b in zip(x,chosen))==mincost
        records.append(dict(id=i,mutation=MUTANTS[i],input=x,base=[a,b],args=args,values=values,
            schedule=schedule,hit=hit,chosen=chosen,mincost=mincost,unranked=find(plan(t,x,pairs,False)),
            uniform=[find(random.Random(s*101+i).sample(range(len(args)),len(args))) for s in range(7219,7249)]))
    (OUT/'lens.json').write_text(json.dumps(records,indent=1))
    (ROOT/'generated'/'test_lens.py').write_text('\n'.join(tests),encoding='utf8')
    print('seed',sum(r['hit']==0 for r in records),'misses',[r['id'] for r in records if r['hit']==None])
if __name__=='__main__':main()

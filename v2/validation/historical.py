"""Reconstruct supported calls only. Never load the source repository."""
import json,sys,warnings
from types import SimpleNamespace
from history_mine import lock,BASE,E
sys.path.insert(0,str(BASE.parent))
from search import make_input,domain,edit,plan,scan,cost,observe,success,baselines
from targets import Task
import numpy as np
import pandas as pd

def adapt(r):
    prefix,func=r['api'].rsplit('.',1)
    opt=r['option']
    if prefix in ('np','numpy'):
        if func not in set('sum mean average prod std var max min amax amin median any all argmin argmax argsort sort nanmedian nanmean nanstd nanvar cumsum diff unique ravel round quantile percentile'.split()):return None
        def call(x,v):
            args=(.25,) if func=='quantile' else (25,) if func=='percentile' else ()
            return getattr(np,func)(x,*args,**({} if v=='DEFAULT' else {opt:v}))
        label='numpy'
    else:
        if func not in set('sum mean prod std var max min median any all argmin argmax cumsum diff rank value_counts dropna drop_duplicates duplicated nunique sort_values shift quantile'.split()):return None
        def call(x,v):
            obj=pd.Series(x) if x.ndim==1 else pd.DataFrame(x)
            return getattr(obj,func)(**({} if v=='DEFAULT' else {opt:v}))
        label='inferred pandas receiver'
    rule={'skipna':'missing','dropna':'missing','keep':'ties','method':'ties','axis':'axis','ddof':'dispersion','min_count':'missing'}.get(opt,'order')
    return Task(label+'.'+func,opt,r['before'],r['after'],rule,call),label
def main():
    assert lock()==json.loads((E/'historical-lock.json').read_text())
    data=json.loads((E/'changes.json').read_text())
    for r in data['cases']:
        adapter=adapt(r)
        if adapter is None:r['status']='unsupported';continue
        t,r['receiver']=adapter
        r['cases']=[]
        for seed in ([1.,2.,3.,4.],[2.,2.,2.,2.],[0.,1.,0.,1.]):
            x=make_input(t,seed)
            rec={'base':observe(t,x)}
            r['cases'].append(rec)
            if rec['base']!='same':continue
            pairs,letters=domain(x)
            kinds=[observe(t,edit(x,p,letters)) for p in pairs]
            ranked=plan(t,x,pairs)
            rec.update(feasible=any(map(success,kinds)),kinds=kinds,
                       lens=scan(ranked,kinds,4)[0],lexical=scan(list(range(len(pairs))),kinds,4)[0],
                       random=sum(bool(scan(dict(baselines(pairs,s))['random'],kinds,4)[0]) for s in range(7219,7249))/30)
        r['status']='probed'
    (E/'historical-scores.json').write_text(json.dumps(data,indent=1))
    print('Scoring complete')
if __name__=='__main__':
    warnings.simplefilter('ignore')
    main()

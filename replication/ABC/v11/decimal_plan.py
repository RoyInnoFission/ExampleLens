from rounding import *
from protected import maximize,predict
from lens11 import schedule,consensus
from distance11 import vectors
sys.path.insert(0,str(H.parent/'v10'))
import lens10
import numpy as np
def raw_baselines(xs,known,test):
    def feat(t):
        c,s,k=t
        return [c,s,k,c/10**s,c/10**(s-k),1]
    f=np.array(list(map(feat,xs)));a=f[list(known)]
    y=np.array(list(known.values()),float)
    nearest=np.argmin(((f[test,None,:]-a[None,:,:])**2).sum(axis=2),axis=1)
    reg=f[test]@np.linalg.lstsq(a,y,rcond=None)[0]
    bank=lens10.space(xs,set(known.values()))
    fit=[p for p in bank if all(p[i]==z for i,z in known.items())]
    return dict(v10=[consensus(fit,i) for i in test],knn=[str(int(n)) for n in y[nearest]],linear=[str(round(n)) for n in reg])
def run():
    b=make();save('decimal-bank.json',b)
    pool={m:[reference(x,m) for x in b['pool']] for m in modes};save('decimal-pool.json',pool)
    lock('decimal-design.json',['decimal-releases.json','decimal-hashes.json','round_plan.md','rounding.py','decimal_plan.py','decimal_collect.py','protected.py','decimal-bank.json','decimal-pool.json','lens11.py','distance11.py','common.py','../v10/lens10.py'])
    xs=list(map(tuple,b['pool']+b['challenge']));test=list(range(16,len(xs)))
    views=[engine(xs,f) for f in [dec,frac]]
    info=maximize(views)
    print(info,len(test),flush=True);save('decimal-optimum.json',info)
    forecasts={}
    for mode,y in pool.items():
        ix=info['indices']
        z=predict(views,ix,y,test)
        active=list(schedule(xs[:16],y.__getitem__,vectors(views)))
        for key,ii in [('adaptive',active),('first',list(range(8))),('pair',info['pair_indices'])]:
            z[key]=predict(views,ii,y,test)['protected']
        z.update(raw_baselines(xs,{j:y[j] for j in ix},test))
        forecasts[mode]=dict(predictions=z,active=active)
        print(mode,flush=True)
    save('decimal-predictions.json',forecasts)
    lock('decimal-lock.json',['decimal-design.json','decimal-optimum.json','decimal-predictions.json'])
if __name__=='__main__':run()

"""Enumerate the complete one-substitution neighbourhood including an unseen token."""
from operators11 import columns
from distance11 import *
def neighbourhood(v,ix,labels):
    yield tuple(labels)
    for k,j in enumerate(ix):
        for value in sorted({p[j] for p in v}|{'OUTSIDE'}):
            if value!=labels[k]:
                a=list(labels);a[k]=value;yield tuple(a)
def sweep(views,ix,y,truth):
    v=vectors(views);n=len(truth);full=(1<<n)-1
    bank=[set(t.values()) for t in views]
    values=[tuple(p[i] for i in ix) for p in v]
    positions=[sum(1<<j for j,z in enumerate(p[16:]) if z==truth[j]) for p in v]
    memo={}
    def assess(ids):
        if not ids:return (0,0)
        if ids not in memo:
            hit=positions[ids[0]];bad=full^hit
            for h in ids[1:]:
                hit&=positions[h]
                if bad:bad&=sum(1<<j for j,(a,b) in enumerate(zip(v[ids[0]][16:],v[h][16:])) if a==b)
            memo[ids]=hit,bad
        return memo[ids]
    ok={};bad={};clean={};minimum={}
    for num,labels in enumerate(neighbourhood(v,ix,[y[i] for i in ix]),1):
        dist=[sum(a!=b for a,b in zip(p,labels)) for p in values];lo=min(dist)
        best=tuple(i for i,d in enumerate(dist) if d==lo)
        close=tuple(i for i,d in enumerate(dist) if d<=1)
        safe=all(any(v[i] in view for i in close) for view in bank)
        rules={'el11':close if safe else (), 'nearest_rule':best[:1], 'tied_nearest':best,
               'fit_union':best if lo==0 else (), 'single_view':tuple(i for i in close if v[i] in bank[0])}
        for k,ids in rules.items():
            corr,err=assess(ids)
            ok[k]=ok.get(k,full)&corr;bad[k]=bad.get(k,0)|err
            minimum[k]=min(minimum.get(k,n),corr.bit_count())
            if num==1:clean[k]=(corr.bit_count(),err.bit_count())
    space=any(list(p[16:])==truth and list(p[:16])==y for p in v)
    if space:assert not bad['el11']
    if all(set(t.values())==set(v) for t in views) and space:
        # A competitor intersects the unit ball iff its query distance is at most two.
        ids=tuple(i for i,q in enumerate(values) if sum(a!=y[j] for a,j in zip(q,ix))<=2)
        assert assess(ids)[0]==ok['el11']
    return [dict(method=k,n=n,patterns=num,in_space=int(space),clean=clean[k][0],clean_errors=clean[k][1],
            worst=minimum[k],always=ok[k].bit_count(),ever_wrong=bad[k].bit_count()) for k in ok]
def run():
    verify('holdout-lock.json');verify('transfer-design.json');verify('design.json')
    b=read('transfer-bank.json');p=read('transfer-predictions.json');g=read('transfer-key.json');y=read('transfer-pool.json')
    xs=b['pool']+b['challenge'];views=[columns(xs,'date',j) for j in [0,1]]
    ix,d=design(views);assert dict(indices=ix,**d)==read('code.json')
    out=[]
    for task,r in p.items():
        for name,indices in [('design',ix),('first',list(range(8))),('adaptive-fixed',r['active'])]:
            assert len(set(indices))==8
            for z in sweep(views,indices,y[task],g[task]):
                out.append(dict(task=task,policy=name,**z))
    write('substitutions.csv',out)
    for policy,m in sorted({(r['policy'],r['method']) for r in out}):
        sel=[r for r in out if r['policy']==policy and r['method']==m]
        print(policy,m,*[sum(r[f] for r in sel) for f in ['n','patterns','clean','worst','always','ever_wrong','in_space']],flush=True)
    # Two ordinary out-of-dictionary tasks plus a deliberate indistinguishability control.
    from datetime import date,timedelta
    def next_business(x):
        t=date(*x[:3])+timedelta(days=1)
        while t.weekday()>=5:t+=timedelta(days=1)
        return str(t.year*10000+100*t.month+t.day)
    outside=[]
    for name,func in [('business',next_business),('decade',lambda x:str(x[0]//10)),
       ('unrepresented exception',lambda x:str(x[0]+int(x[0] not in {v[0] for v in b['pool']})))]:
        a=list(map(func,xs))
        for z in sweep(views,ix,a[:16],a[16:]):
            assert not z['in_space']
            outside.append(dict(task=name,**z))
    write('outside.csv',outside)
if __name__=='__main__':run()

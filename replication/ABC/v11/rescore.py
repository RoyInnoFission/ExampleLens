"""Outcomes for the extension. Freeze the method without changing earlier locks."""
from robustness import *
from protected import maximize
def extra():
    b=read('transfer-bank.json');p=read('transfer-predictions.json');y=read('transfer-pool.json');g=read('transfer-key.json')
    views=[columns(b['pool']+b['challenge'],'date',i) for i in (0,1)]
    v=read('transfer-bank-date-optimal.json')
    assert v==maximize(views)
    out=[]
    for op in p:
        for z in sweep(views,v['indices'],y[op],g[op]):
            out.append(dict(task=op,policy='exact',**z))
    write('refinement.csv',out)
    summary=[]
    data=rows('substitutions.csv')+rows('refinement.csv')
    for pol,m in sorted({(r['policy'],r['method']) for r in data}):
        sel=[r for r in data if (r['policy'],r['method'])==(pol,m)]
        summary.append(dict(policy=pol,method=m,ops=len(sel),**{k:sum(int(r[k]) for r in sel) for k in ['n','patterns','clean','worst','always','ever_wrong']}))
    write('guarantee.csv',summary)
    print([r for r in summary if r['method']=='el11'])
if __name__=='__main__':extra()

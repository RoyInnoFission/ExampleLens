"""Retrospective failure-level checks. Hold the clean query schedule fixed."""
from robustness import neighbourhood
from common import *
from oracle11 import candidates,decode,vectors
from analyze11 import same

def collect():
    cases=defaultdict(list)
    for w in rows('witnesses.csv'):
        cases[w['id'],w['op']].append((int(w['index']),w['answer']))
    for w in read('money-changes.json'):
        if w['change']=='repair':
            assert w['pkg']=='currency.js' and w['before']=='1.1.4' and w['after']=='1.2.0'
            cases['C133','HALF_UP'].append((w['index'],w['expected']))
    out=[]
    for domain,b,plan,targets,forecast in [
        ('date',read('bank.json')['date'],read('bank-date-optimal.json'),read('pool.json'),read('predictions.json')),
        ('round',read('decimal-bank.json'),read('decimal-optimum.json'),read('decimal-pool.json'),read('decimal-predictions.json'))]:
        views=candidates(domain,b['pool'],b['challenge']);vs=vectors(views)
        assert plan['common_backends']
        for (issue,op),group in cases.items():
            if op not in targets:continue
            idx=[j for j,y in group]
            assert len(set(idx))==len(idx)
            assert any(list(p[:16])==targets[op] and all(p[j+16]==y for j,y in group) for p in vs)
            active=forecast[op]['active' if domain=='round' else 'indices']
            for method,ix in [('first',list(range(8))),('adaptive-fixed',active),('pair',plan['pair_indices']),('exact',plan['indices'])]:
                always=set(idx)
                for t,labels in enumerate(neighbourhood(vs,ix,[targets[op][i] for i in ix]),1):
                    pred=decode(views,dict(zip(ix,labels)))[0]
                    assert all(pred[j] is None or same(pred[j],y) for j,y in group)
                    hits={j for j,y in group if same(pred[j],y)}
                    if t==1:clean=len(hits)
                    always&=hits
                out.append(dict(issue=issue,op=op,policy=method,n=len(group),clean=clean,always=len(always),patterns=t))
    assert sum(r['n'] for r in out)==4*(len(rows('witnesses.csv'))+110)
    write('repair-stress.csv',out)
    for policy in ['first','adaptive-fixed','pair','exact']:
        for ids in [{'C133'},set(r['issue'] for r in out)-{'C133'}]:
            s=[r for r in out if r['issue'] in ids and r['policy']==policy]
            print(policy,*[sum(r[k] for r in s) for k in ['n','clean','always']],sorted(ids-{r['issue'] for r in s if r['always']}))
if __name__=='__main__':collect()

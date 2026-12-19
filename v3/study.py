import sys,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from evaluate import H,read,sha,dump,run,SEEDS,prepare
from lock import check
from invoke import worker
from oracles import CASES,valid,expected,classify
def design():
    return {n:sha(H/n) for n in ['freeze.json','roster.json','sources.json','examples.py','examples.json','worker.cjs','invoke.py','oracles.py','study.py','design.md']}
def compute(k):
    c=read(H/'sources.json')[k];rule,kind,ref,desc=CASES[k]
    calls=[ref];rows=[]
    for arm,seeds in [('fixed_seeds',SEEDS),('parent_inputs',[r['x'] for r in read(H/'examples.json')[k]])]:
        for i,x in enumerate(seeds):
            xs,_,costs=prepare(x,rule,kind)
            loc=[]
            for v in xs:
                loc.append(len(calls) if valid(k,v) else None)
                if valid(k,v):calls.append(v)
            rows.append(dict(arm=arm,i=i,seed=x,inputs=xs,loc=loc))
    answers=list(map(lambda x:expected(k,x),calls))
    runs={}
    for role in ['old','fix','fix','old']:
        v=worker(k,role,calls)
        assert len(v)==len(calls)
        if role in runs:assert v==runs[role],(k,role)
        runs[role]=v
    obs=[dict(input=x,expected=e,old=a,fix=b,status=classify(a,b,e)) for x,e,a,b in zip(calls,answers,runs['old'],runs['fix'],strict=True)]
    confirmed=obs[0]['status'] in ('value','exception')
    for r in rows:
        i=r['loc'][0];r['base']=obs[i]['status'] if i!=None else 'invalid'
        r['eligible']=confirmed and r['base']=='pass'
    print(k,obs[0]['status'],len(calls),flush=True)
    return dict(key=k,repo=c['repo'],rule=rule,kind=kind,description=desc,confirmed=confirmed,observations=obs,rows=rows)
if __name__=='__main__':
    check()
    if '--lock' in sys.argv:
        with (H/'design-lock.json').open('x') as f:json.dump(design(),f,indent=1)
        print(sha(H/'design-lock.json'));sys.exit()
    assert design()==read(H/'design-lock.json')
    path=H/'observations.json'
    if '--offline' in sys.argv:records=read(path)
    else:
        with ThreadPoolExecutor(3) as ex:records=list(ex.map(compute,CASES))
        if path.exists():assert records==read(path)
        else:dump(path,records)
    run(records,H/'scores.json')

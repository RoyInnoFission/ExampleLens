"""Audit schedules, fresh-process witnesses, sensitivity, and additional baselines."""
import json,sys,collections,statistics,importlib.util,math
from concurrent.futures import ThreadPoolExecutor
from study import design
from evaluate import read,write,H,V2,dump,sha,score
from oracles import expected,valid,classify
from invoke import worker
from lock import check

def live(c):
    # Replay all successful witnesses plus both versions of the control, in reverse input order.
    probes={0}
    for r in c['rows']:
        if r['eligible']:
            probes.update(j for j in r['loc'] if j!=None and c['observations'][j]['status'] in ('value','exception'))
    inputs=[c['observations'][j] for j in sorted(probes,reverse=True)]
    for role in ['fix','old']:
        assert worker(c['key'],role,[o['input'] for o in inputs])==[o[role] for o in inputs]
    return len(inputs)

def audit(repeat=False):
    check()
    assert design()==read(H/'design-lock.json')
    scores=read(H/'scores.json')
    cases=read(H/'observations.json');links=[];evidence=[];methods=[];extra={}
    spec=importlib.util.spec_from_file_location('numeric_study',V2/'study.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    for c in cases:
        k=c['key'];o=c['observations'][0];v=read(H/'sources.json')[k]
        url='https://github.com/'+c['repo']+'/commit/'
        assert c['confirmed']==(o['status'] in ('value','exception'))
        links.append(dict(key=k,repo=c['repo'],parent=url+v['old'],fix=url+v['fix'],api=v['api'],context=c['description'],rule=c['rule'],domain=c['kind'],confirmed=c['confirmed'],
                         input=json.dumps(o['input']),expected=json.dumps(o['expected']),old_return=json.dumps(o['old']),new_return=json.dumps(o['fix'])))
        for x in c['observations']:
            assert x['expected']==expected(k,x['input'])
            assert classify(x['old'],x['fix'],x['expected'])==x['status']
    for arm,r in scores.items():
        pairs=[(c,row) for c in cases for row in c['rows'] if row['arm']==arm]
        count=collections.Counter(row['base'] if c['confirmed'] else 'unconfirmed' for c,row in pairs)
        q=[(c,row) for c,row in pairs if row['eligible']]
        assert len(q)==r['n']==count['pass']
        feasible=[];finite=[];hyp=[0]*30
        for i,(c,row) in enumerate(q):
            t=r['tasks'][i]
            assert (t['case'],t['seed'])==(c['key'],row['i'])
            flags=[];nums=[]
            for j,(x,loc) in enumerate(zip(row['inputs'][1:],row['loc'][1:],strict=True)):
                assert (loc is not None)==valid(c['key'],x)
                if loc is not None:assert c['observations'][loc]['input']==x
                hit=loc!=None and c['observations'][loc]['status'] in ('value','exception')
                flags.append(hit)
                if hit:nums.append(sum(a!=b for a,b in zip(x,row['seed'])))
            assert bool(nums)==t['feasible']
            if nums:feasible.append(i)
            if any(ok and None not in row['inputs'][j+1] for j,ok in enumerate(flags)):finite.append(i)
            for seed in range(30):
                draw=mod.hypothesis_draws(len(flags),seed+7219)
                hyp[seed]+=int(any(flags[j] for j in draw))
            for name,runs in r['runs'].items():
                ids=[j for a,j,status in runs['trace'] if a==i]
                assert len(ids)==len(set(ids))
                if name!='exhaustive':assert len(ids)<=(8 if name in ('dynamic','round_robin') or '_pool' in name else 4)
                assert (i in runs['solved'])==any(flags[j] for j in ids)
                if any(flags[j] for j in ids):
                    assert flags[ids[-1]] and not any(flags[j] for j in ids[:-1])
                    if name in ('v3','dynamic','exhaustive'):
                        assert min(nums)==sum(a!=b for a,b in zip(row['inputs'][1+ids[-1]],row['seed']))
            evidence.append(dict(arm=arm,**{k:v for k,v in t.items() if k!='witness'},witness=json.dumps(t.get('witness')),finite_reachable=i in finite))
        visible={c['key'] for c,v in pairs if c['confirmed'] and v['base'] in ('value','exception')}
        assert sorted(visible)==r['visible']
        for name,rr in r['runs'].items():
            assert len(rr['trace'])==rr['queries']
            if name!='exhaustive':assert rr['queries']<=4*len(q)
            assert rr['new']==sorted({q[i][0]['key'] for i in rr['solved']}-visible)
        ab=set(r['runs']['v3']['solved']);cd=set(r['runs']['v2']['solved'])
        finbugs={q[i][0]['key'] for i in finite}
        extra[arm]=dict(counts=dict(count),inputs=len(pairs),eligible_bugs=len(set(c['key'] for c,_ in q)),
              visible_bugs=len(visible),feasible=len(feasible),finite_feasible=len(finite),finite_additional=sorted(finbugs-visible),
              hypotheses=hyp,hypothesis_mean=statistics.mean(hyp),both=len(ab&cd),only_v3=len(ab-cd),only_v2=len(cd-ab),
              neither=len(q)-len(ab|cd),edits=sum(len(v['inputs'])-1 for c,v in q),
              budget_changes=sum(t['dynamic_queries']!=t['v3_queries'] for t in r['tasks']))
        for method,s in r['summary'].items():methods.append(dict(arm=arm,method=method,**s))
        print(arm,{k:v for k,v in extra[arm].items() if k!='hypotheses'})
    write(H/'methods.csv',methods);write(H/'eligible.csv',evidence);write(H/'commits.csv',links)
    dump(H/'audit.json',extra)
    if repeat:
        with ThreadPoolExecutor(3) as ex:counts=list(ex.map(live,cases))
        print('independent fresh probes per side',sum(counts))
        dump(H/'recheck.json',dict(zip([c['key'] for c in cases],counts)))
if __name__=='__main__':audit('--live' in sys.argv)

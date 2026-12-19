from frozen import HERE as H,verify,sha,SEEDS,prepare
from checks import CASES,expected,valid,agrees,classify
import sys,json,subprocess,os,statistics,csv,itertools
from concurrent.futures import ThreadPoolExecutor
def read(n):return json.loads((H/n).read_text(encoding='utf8'))
def fmt(v):return json.dumps(v,indent=1,allow_nan=False)
def spec():return {n:sha(H/n) for n in ['freeze.json','sources.json','selection.json','examples.json','examples.py','checks.py','worker.py','paired.py','design.md']}
def worker(k,role,queries):
    py=os.environ.get('PAIR_PYTHON',str(H.parent/'.pygen'/'Scripts'/'python.exe'))
    p=subprocess.run([py,'-I','-B',str(H/'worker.py'),k,role],text=True,input=json.dumps(queries),capture_output=True,timeout=55)
    if p.returncode:raise RuntimeError(k+role+' '+p.stderr[-1100:])
    return json.loads(p.stdout)
def run(k):
    c=read('sources.json')[k]
    rule,kind,anchor,source=CASES[k]
    rows=[]
    calls=[(anchor,True)]
    for arm,values in [('fixed_seeds',SEEDS),('parent_inputs',[v['values'] for v in read('examples.json')[k]['inputs']])]:
        for i,x in enumerate(values):
            xs,orders,costs=prepare(x,rule,kind)
            first=len(calls)
            loc=[]
            for y in xs:
                loc.append(len(calls) if valid(k,y) else None)
                if valid(k,y):calls.append((y,False))
            rows.append(dict(arm=arm,i=i,seed=x,inputs=xs,loc=loc,costs=costs,orders=orders))
    answers=[expected(k,x,ref) for x,ref in calls]
    runs={}
    for role in ['old','fix','fix','old']:
        result=worker(k,role,calls)
        assert len(result)==len(answers)
        if role in runs:assert runs[role]==result,(k,role)
        runs[role]=result
    obs=[dict(input=x,expected=e,old=a,fix=b,status=classify(a,b,e)) for (x,_),e,a,b in zip(calls,answers,runs['old'],runs['fix'],strict=True)]
    reference=obs[0]
    confirmed=reference['status'] in ('exception','value')
    for r in rows:
        status=[obs[j]['status'] if j!=None else 'invalid' for j in r['loc']]
        r['base']=status[0]
        r['eligible']=confirmed and status[0]=='pass' and agrees(obs[r['loc'][0]]['old'],obs[r['loc'][0]]['fix'])
        o=r.pop('orders')
        r['lens_order']=o['lens']
        if not r['eligible']:continue
        hits=[j for j,v in enumerate(status[1:]) if v in ('exception','value')]
        r['minimum']=min([r['costs'][j] for j in hits],default=None)
        r['first']={name:next((trial for trial,j in enumerate(order,1) if j in hits),None) for name,order in o.items()}
        h=r['first']['lens']
        if h:
            j=o['lens'][h-1]
            assert r['minimum']==r['costs'][j]
            r['witness']=r['loc'][1+j]
    print(k,reference['status'],len(rows),flush=True)
    return dict(key=k,repo=c['repo'],rule=rule,kind=kind,source=source,confirmed=confirmed,observations=obs,rows=rows)
def summary(records):
    table=[]
    for scope in ['fixed_seeds','parent_inputs']:
        sets={}
        for rec in records:
            k=rec['key']
            rows=[r for r in rec['rows'] if r['arm']==scope]
            eligible=[r for r in rows if r['eligible']]
            n=sum(r['base'] in ('value','exception') for r in rows) if rec['confirmed'] else 0
            def solved(key):return sum((r['first'][key] or 100)<=4 for r in eligible)
            line=dict(arm=scope,project=rec['repo'],case=k,confirmed=rec['confirmed'],inputs=len(rows),visible=n,eligible=len(eligible),
                feasible=sum(r['minimum']!=None for r in eligible),lens=solved('lens'),cartesian=solved('cartesian'),generic=solved('generic'),
                random=round(statistics.mean(solved(str(s)) for s in range(7219,7249)),4),new_bug=bool(solved('lens') and n==0))
            table.append(line)
            if eligible:sets[k]=eligible
        totals={field:sum(line[field] for line in table if line['arm']==scope) for field in list(line)[4:]}
        for name in ['lens','cartesian','generic','random']:
            keys=[str(i) for i in range(7219,7249)] if name=='random' else [name]
            totals[name]=statistics.mean(sum((r['first'][key] or 100)<=4 for a in sets.values() for r in a) for key in keys)
            totals[name+'_bugs']=statistics.mean(sum(any((r['first'][key] or 100)<=4 for r in a) for a in sets.values()) for key in keys)
        print(scope,len(sets),totals)
    return table
if __name__=='__main__':
    assert read('freeze.json')==verify()
    if '--lock' in sys.argv:
        with (H/'design-lock.json').open('x') as f:f.write(fmt(spec()))
        print(sha(H/'design-lock.json'))
        sys.exit()
    assert read('design-lock.json')==spec()
    with ThreadPoolExecutor(3) as pool:records=list(pool.map(run,CASES))
    dest=H/'paired-results.json'
    if dest.exists():assert read(dest.name)==records
    else:dest.write_text(fmt(records))
    table=summary(records)
    with (H/'paired.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=table[0]);w.writeheader();w.writerows(table)

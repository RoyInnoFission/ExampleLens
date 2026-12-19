"""Supplementary, indirect Pynguin proposal comparison using fixed-side response tables.
Never import generated tests during scoring. Extract literal arguments with the AST.
"""
import json,sys,pathlib,ast,os,subprocess,hashlib,time
H=pathlib.Path(__file__).resolve().parent
OUT=H/'pynguin'
def read(n):return json.loads((H/n).read_text())
def table():
    result=[]
    for arm in ['fixed_seeds','parent_inputs']:
        for c in read('observations.json'):
            for r in c['rows']:
                if r['arm']!=arm or not r['eligible']:continue
                a=[c['observations'][j] if j!=None else None for j in r['loc'][1:]]
                result.append((arm,[json.dumps(x['fix']) if x else 'invalid' for x in a],
                                   [x!=None and x['status'] in ('value','exception') for x in a]))
    return result
def make():
    p=H/'.proposals'
    p.mkdir(exist_ok=True)
    # Only fixed responses are visible to generation. Branch-free lookup by integer argument.
    src='\n'.join(f'def task{i}(x: int) -> str:\n    return {values!r}[x % {len(values)}]\n' for i,(_,values,_) in enumerate(table()))
    (p/'responses.py').write_text(src)
    for seed in range(7219,7224):
        dest=OUT/str(seed)
        dest.mkdir(parents=True,exist_ok=True)
        if (dest/'record.json').exists():continue
        args=['--project-path',str(p),'--module-name','responses','--output-path',str(dest),'--assertion-generation','SIMPLE','--maximum-search-time','15','--seed',str(seed),
              '--none-weight','0','--any-weight','0','--callable-argument-probability','0','--use-master-worker','false','--subprocess-if-recommended','false','--filter-assertions-in-subprocess','false']
        start=time.perf_counter()
        r=subprocess.run([str(pathlib.Path(sys.executable).parent/'pynguin.exe'),*args],env=dict(os.environ,PYNGUIN_DANGER_AWARE='1',PYTHONHASHSEED='137',PYTHONDONTWRITEBYTECODE='1'),cwd=p,capture_output=True,text=True,errors='replace',timeout=180)
        if r.returncode:raise RuntimeError((r.stdout+r.stderr)[-600:])
        test=dest/'test_responses.py'
        meta=dict(seed=seed,elapsed=time.perf_counter()-start,digest=hashlib.sha256(test.read_bytes()).hexdigest())
        (dest/'record.json').write_text(json.dumps(meta))
        print(seed,test.stat().st_size,flush=True)
def replay():
    tasks=table()
    result=[]
    for seed in range(7219,7224):
        f=OUT/str(seed)/'test_responses.py'
        assert hashlib.sha256(f.read_bytes()).hexdigest()==json.loads((f.parent/'record.json').read_text())['digest']
        inputs=[[] for t in tasks]
        skipped=0
        for body in ast.parse(f.read_bytes()).body:
            if not isinstance(body,ast.FunctionDef):continue
            env={}
            for s in body.body:
                if not isinstance(s,(ast.Assign,ast.Expr)):continue
                a=s.value
                if isinstance(a,ast.Call) and isinstance(a.func,ast.Attribute) and a.func.attr.startswith('task'):
                    idx=int(a.func.attr[4:])
                    v=a.args[0] if a.args else a.keywords[0].value
                    if isinstance(v,ast.Name):arg=env.get(v.id)
                    else:
                        try:arg=ast.literal_eval(v)
                        except (ValueError,TypeError):arg=None
                    if type(arg)==int:inputs[idx].append(arg)
                    else:skipped+=1
                if isinstance(s,ast.Assign) and isinstance(s.targets[0],ast.Name):
                    try:env[s.targets[0].id]=ast.literal_eval(a)
                    except (ValueError,TypeError):env[s.targets[0].id]=None
        rec=dict(seed=seed,skipped=skipped,inputs=inputs)
        for arm in ['fixed_seeds','parent_inputs']:
            subset=[(inputs[i][:4],ok) for i,(a,_,ok) in enumerate(tasks) if a==arm]
            rec[arm]=dict(reached=sum(bool(v) for v,_ in subset),queries=sum(len(v) for v,_ in subset),hits=sum(any(ok[x%len(ok)] for x in v) for v,ok in subset))
        print(seed,skipped,rec['fixed_seeds'],rec['parent_inputs'])
        result.append(rec)
    (H/'proposals.json').write_text(json.dumps(result,indent=1))
if __name__=='__main__':
    if '--generate' in sys.argv:make()
    replay()

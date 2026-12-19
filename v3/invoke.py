import subprocess,json
from fetch import H,S,sha
def worker(k,role,inputs):
    c=json.loads((H/'sources.json').read_text())[k]
    sources={}
    for name,digest in c[role+'_files'].items():
        if not name.endswith('.js'):continue
        b=(S/k/role/name).read_bytes()
        assert sha(b)==digest
        sources[name]=b.decode('utf8')
    obj=dict(key=k,entry=c['file'],sources=sources,inputs=inputs)
    p=subprocess.run(['node','--permission','--allow-fs-read='+str(H/'worker.cjs'),'--experimental-vm-modules','--no-warnings',str(H/'worker.cjs')],
        input=json.dumps(obj),capture_output=True,text=True,encoding='utf8',timeout=90)
    if p.returncode:raise RuntimeError(k+role+' '+p.stderr[:850])
    return json.loads(p.stdout)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    cases=json.loads((H/'sources.json').read_text())
    with ThreadPoolExecutor(3) as ex:
        jobs=[ex.submit(worker,k,r,[]) for k in cases for r in ['old','fix']]
        for j in jobs:
            if j.exception():print(j.exception());break
        else:print(len(jobs),'module imports passed without queries')

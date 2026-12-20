from base12 import *
import subprocess,zipfile,tarfile,re
def locate(r,d):
    p=d/'docs'/(r['key']+'.tgz')
    assert digest(p.read_bytes())==r['sha256']
    return p
def module(r,d):
    n=r['pkg']+'.py';path=locate(r,d)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:return z.read(n)
    with tarfile.open(path) as z:
        p=next(k for k in z.getnames() if k.endswith('/'+n))
        return z.extractfile(p).read()
def py(r,d,helper):
    dest=d/'python'/r['key'];dest.mkdir(exist_ok=True,parents=True)
    (dest/'jsonpatch.py').write_bytes(module(r,d));(dest/'jsonpointer.py').write_bytes(helper)
    def execute(pairs):
        q=subprocess.run([sys.executable,'-I','-S','-B',str(H/'recordworker.py'),str(dest)],input=enc(pairs),capture_output=True,timeout=30,cwd=dest)
        if q.returncode:raise ValueError(q.stderr.decode(errors='ignore').splitlines()[-1][:120])
        return json.loads(q.stdout)
    return execute
def js(r,d):
    import quickjs
    n=r['pkg'];scripts={}
    with tarfile.open(locate(r,d)) as z:
        for t in z:
            p=t.name.partition('/')[2]
            if t.isfile() and re.fullmatch(r'(?:(?:lib|src|dist)/)?[a-zA-Z0-9_.-]+\.js',p) and t.size<1000000:
                scripts[p[:-3]]=z.extractfile(t).read().decode('utf-8-sig')
    choices={'fast-json-patch':['dist/fast-json-patch','dist/json-patch-duplex.min','src/json-patch-duplex','index'],
     'rfc6902':['dist/rfc6902','rfc6902','rfc6902.min','index'],'jiff':['jiff'],'json8-patch':['index']}
    main=next((k for k in choices[n] if k in scripts),None)
    if main is None:raise ValueError('no entry')
    def execute(pairs):
        ctx=quickjs.Context();ctx.set_time_limit(15);ctx.set_memory_limit(80000000)
        return json.loads(ctx.eval((H/'recordworker.js').read_text()+'(...'+enc([n,scripts,main,pairs]).decode()+')'))
    return execute
def run(d):
    check('method-lock.json');check('record-lock.json')
    lock('records-run-lock.json',['record-lock.json','record-roster.json','record-archives.json','record_run.py','recordworker.js','recordworker.py'])
    sys.path.insert(0,str(d/'docengine'))
    roster=read('record-archives.json');inputs=read('records.gz')['xs']
    helper=module(next(z for z in roster if z['pkg']=='jsonpointer'),d);out={}
    for r in roster:
        if r['pkg']=='jsonpointer':continue
        k=r['key']
        if 'error' in r:out[k]={'error':'archive'};continue
        try:
            func=py(r,d,helper) if r['pkg']=='jsonpatch' else js(r,d)
            a=func(inputs);b=func(inputs[::-1])[::-1]
            assert len(inputs)==len(a)==len(b)
            out[k]=dict(forward=a,unstable=[i for i,(x,y) in enumerate(zip(a,b)) if enc(x)!=enc(y)])
        except AssertionError:raise
        except Exception as e:out[k]=dict(error=str(e).splitlines()[0][:110])
    print(Counter(v.get('error','ran') for v in out.values()),flush=True)
    save('record-traces.gz',out)
if __name__=='__main__':run(Path(sys.argv[1]).resolve())

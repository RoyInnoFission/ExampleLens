from base12 import *
import tarfile,time
from acquire import names
paths={'earcut':['dist/earcut.dev.js','dist/earcut.min.js','src/earcut.js'],
       'diff':['dist/diff.js','diff.js'],'fast-diff':['diff.js'],
       'js-yaml':['dist/js-yaml.js'],'yamljs':['dist/yaml.debug.js','dist/yaml.js','bin/yaml.js'],
       'fraction.js':['fraction.cjs','fraction.js','dist/fraction.js','dist/fraction.min.js'],
       'lz-string':['libs/lz-string.js','libs/lz-string-1.3.3.js']}
def one(r,raw,root):
    import quickjs
    name=r['pkg']
    if 'error' in r:return dict(error='download')
    p=root/name/(r['key']+'.tgz')
    assert digest(p.read_bytes())==r['sha256']
    with tarfile.open(p) as z:
        by={t.name.partition('/')[2]:t for t in z if t.isfile() and t.size<3000000}
        f=next((s for s in paths[name] if s in by),None)
        if not f:return dict(error='no standalone build')
        code=z.extractfile(by[f]).read().decode('utf-8-sig')
    def execute(xs):
        ctx=quickjs.Context();ctx.set_memory_limit(96000000);ctx.set_time_limit(15)
        data=enc([name,r['ver'],code,xs]).decode()
        return json.loads(ctx.eval((H/'bridge12.js').read_text('utf8')+'(...'+data+')'))
    try:
        a=execute(raw);b=execute({k:y[::-1] for k,y in raw.items()})
    except Exception as e:return dict(error=str(e).splitlines()[0][:130],entry=f)
    assert a.keys()==b.keys()
    for k,t in a.items():
        if 'error' in t:assert t==b[k];continue
        z=b[k]['values'][::-1]
        assert len(z)==len(t['values'])==len(raw[t['group']])
        t['different']={str(i):v for i,v in enumerate(z) if v!=t['values'][i]}
    return dict(entry=f,result=a)
def run(name,root):
    check('method-lock.json')
    lock('adapter-lock.json',['method-lock.json','bridge12.js','replay12.py'])
    sys.path.append(str(root/'engine'));bank=read('predictions.gz')
    groups={'earcut':['mesh'],'diff':['diff','patch'],'fast-diff':['diff'],'js-yaml':['yaml'],'yamljs':['yaml'],'fraction.js':[g for g in bank if g.startswith('math-')],'lz-string':['compress']}
    raw={g:bank[g]['tests'] for g in groups[name]}
    output={};start=time.time()
    for r in read(name+'-archives.json'):
        z=one(r,raw,root);output[r['key']]=z
    print(name,round(time.time()-start,1),Counter(x.get('error') or ','.join(o for o,q in x['result'].items() if 'error' not in q) for x in output.values()),flush=True)
    save(name+'-observations.gz',output)
    assert read(name+'-observations.gz')==output
if __name__=='__main__':
    for name in sys.argv[2:]:run(name,Path(sys.argv[1]))

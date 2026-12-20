from core import *
import zipfile,tarfile,subprocess,re
def python(r,path,xs):
    pack='uniseg' if r['name']=='uniseg' else 'grapheme'
    base=path.parent/'wheels'/r['key']
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            if not re.fullmatch(pack+r'/(?:data/)?[a-zA-Z_0-9]+\.(?:py|json)',name):continue
            p=base/name
            assert base.resolve() in p.resolve().parents
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_bytes(z.read(name))
    def execute(arr):
        t=subprocess.run([sys.executable,'-I','-S','-B',str(X/'worker.py'),str(base),pack],
            input=enc(arr),capture_output=True,timeout=25,cwd=base)
        if t.returncode:raise RuntimeError(t.stderr.decode(errors='replace').splitlines()[-1][:130])
        return json.loads(t.stdout)
    return execute(xs),execute(xs[::-1])[::-1]
def js(r,path,xs):
    import quickjs
    files={}
    with tarfile.open(path) as z:
        for t in z:
            if not t.isfile():continue
            if r['name']=='unicode-segmenter':match=re.fullmatch(r'package/([a-zA-Z_0-9-]+)\.cjs',t.name)
            elif r['name']=='graphemer':match=re.fullmatch(r'package/lib/([a-zA-Z_0-9-]+)\.js',t.name)
            else:match=re.fullmatch(r'package/(index)\.js',t.name)
            if match:files[match[1]]=z.extractfile(t).read().decode('utf8')
    def execute(arr):
        ctx=quickjs.Context();ctx.set_memory_limit(67108864);ctx.set_time_limit(15)
        code=(X/'bridge.js').read_text()+'(...'+enc([r['name'],files,arr]).decode()+')'
        return json.loads(ctx.eval(code))
    return execute(xs),execute(xs[::-1])[::-1]
def replay(d):
    check('forecast-lock.json')
    lock('run-lock.json',['forecast-lock.json','replay.py','worker.py','bridge.js'])
    sys.path.append(str(d/'engine'))
    raw=readfile('inputs.gz');obs={};stats=Counter()
    for r in readfile('roster.json'):
        if r['reason']:continue
        key=r['key'];path=d/(key+'.bin')
        assert sha(path.read_bytes())==r['sha256']
        xs=raw[r['edition']]
        try:
            a,b=(js if r['lang']=='js' else python)(r,path,xs)
            assert len(xs)==len(a)==len(b)
            delta={str(i):p for i,(z,p) in enumerate(zip(a,b)) if z!=p}
            obs[key]=dict(forward=a,reverse_delta=delta);stats[r['name']]+=1
        except Exception as e:
            msg=str(e).splitlines()[0][:145]
            obs[key]=dict(error=msg);stats[msg]+=1
    writefile('traces.gz',obs);print(stats)
if __name__=='__main__':replay(Path(sys.argv[1]).resolve())

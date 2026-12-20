from core import *
from replay import js,python,subprocess
def pure(r,path,xs):
    if r['name']!='pyuegc':return python(r,path,xs)
    def proc(data):
        out=subprocess.run([sys.executable,'-I','-B','-S',str(X/'uegc.py'),str(path)],input=enc(data),
            capture_output=True,timeout=60,cwd=path.parent)
        if out.returncode:raise RuntimeError(out.stderr.decode('utf8',errors='replace').splitlines()[-1])
        return json.loads(out.stdout)
    return proc(xs),proc(xs[::-1])[::-1]
def run(d):
    check('forward-lock.json');check('run-lock.json');check('forecast-lock.json')
    lock('second-engine.json',['forward-lock.json','forward.py','uegc.py'])
    sys.path.append(str(d/'engine2'))
    raw=readfile('inputs.gz');em=readfile('emoji.gz')['inputs'];saved=readfile('traces.gz')
    obs={};stats=Counter()
    for r in readfile('roster.json')+readfile('followup.json'):
        if r['reason']:continue
        k=r['key'];v=r['edition'];p=d/(k+'.bin');assert sha(p.read_bytes())==r['sha256']
        xs=raw[v]+(em if v>='15.1.0' else [])
        try:
            a,b=(js if r['lang']=='js' else pure)(r,p,xs)
            if not len(a)==len(b)==len(xs):raise ValueError('alignment')
            if k in saved and 'forward' in saved[k]:
                if a[:len(raw[v])]!=saved[k]['forward']:raise ValueError('engine mismatch')
            obs[k]=dict(forward=a,reverse_delta={str(i):y for i,(x,y) in enumerate(zip(a,b)) if x!=y})
            stats[r['name']]+=1
        except Exception as e:
            z=str(e).splitlines()[0][:125];obs[k]=dict(error=z);stats[z]+=1
        if len(obs)%10==0:print(len(obs),stats,flush=True)
    writefile('forward-traces.gz',obs)
    print(stats)
if __name__=='__main__':run(Path(sys.argv[1]).resolve())

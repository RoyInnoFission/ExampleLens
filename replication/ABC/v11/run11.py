"""Historical release replay without installation or host callbacks."""
from bank11 import *
import tarfile,quickjs,posixpath,time
ENTRY={'dayjs':['dayjs.min.js','dayjs.js'],'moment':['moment.js'],
       'luxon':['build/cjs-browser/luxon.js','build/node/luxon.js'],
       'date-fns':['index.js','index.cjs'],
       'simple-statistics':['dist/simple-statistics.js','dist/simple_statistics.js','dist/simple-statistics.min.js'],
       'stats-lite':['stats.js'],'d3-array':['dist/d3-array.js','build/d3-array.js'],'jstat':['dist/jstat.js']}
def load(r):
    pkg=r['pkg'];arc=W/'archives'/(r['key']+'.tgz')
    names=ENTRY[pkg];code={}
    with tarfile.open(arc) as z:
        for t in z:
            if not t.isfile() or t.size>1600000:continue
            name=t.name.partition('/')[2]
            if name in names or (pkg=='dayjs' and name.startswith('plugin/') and name.endswith('.js')) or (pkg=='date-fns' and name.endswith(('.js','.cjs')) and not name.startswith(('fp/','locale/','esm/','docs/','cdn')) and not name.endswith(('/test.js','/test.cjs'))):
                code[name]=z.extractfile(t).read().decode('utf-8-sig')
    first=next((n for n in names if n in code),None)
    return first,code
def call(pkg,entry,code,major,kind,points):
    ctx=quickjs.Context();ctx.set_memory_limit(100*1024**2);ctx.set_time_limit(20)
    ctx.set('packed',json.dumps(code))
    ctx.eval('const sources=JSON.parse(packed);\n'+(H/'bridge.js').read_text())
    arg=json.dumps([pkg,entry,major,ops[kind],points])
    raw=json.loads(ctx.eval('invoke(...'+arg+')'))
    return {k:[norm(y) for y in a] for k,a in raw.items()}
def replay(r,b,hashes):
    pkg=r['pkg'];key=r['key'];kind='date' if pkg in ['moment','dayjs','luxon','date-fns'] else 'stats'
    major=int(r['ver'].split('.')[0]);xs=b[kind]['challenge']
    if key=='d3-array@3.2.4':return dict(status='prior helper')
    if sha((W/'archives'/(key+'.tgz')).read_bytes())!=hashes[key]:raise ValueError('archive')
    first,code=load(r)
    if not first:return dict(status='no standalone entry')
    try:
        a=call(pkg,first,code,major,kind,xs)
        z=call(pkg,first,code,major,kind,xs[::-1])
    except quickjs.JSException as e:return dict(status='adapter error',detail=str(e).splitlines()[0][:120])
    if not a:return dict(status='no operations')
    if set(a)!=set(z):return dict(status='inconsistent support')
    delta={k:{str(j):t for j,(s,t) in enumerate(zip(a[k],z[k][::-1],strict=True)) if s!=t} for k in a}
    return dict(status='ran',entry=first,forward=a,reverse_differences={k:v for k,v in delta.items() if v})
def run(group):
    verify('design.json');verify('forecast-lock.json');verify('runner-lock.json')
    h=read('archives.json');b=read('bank.json')
    dest=W/('runs-'+sha((H/'runner-lock.json').read_bytes())[:10]);dest.mkdir(exist_ok=True)
    for pkg in group:
        start=time.perf_counter();out={};tally=Counter();ls=[r for r in read('releases.json') if r['pkg']==pkg]
        for i,r in enumerate(ls):
            path=dest/(r['key']+'.json')
            if path.exists():z=json.loads(path.read_bytes())
            else:
                z=replay(r,b,h)
                path.write_bytes(enc(z))
            tally[z['status']]+=1;out[r['key']]=z
            if i%10==0:print(pkg,i,round(time.perf_counter()-start,1),tally,len(z.get('forward',{})),flush=True)
        import gzip
        put(pkg+'.json.gz',gzip.compress(enc(out),mtime=0))
        print(pkg,tally,flush=True)
if __name__=='__main__':run(sys.argv[1:] or list(ENTRY))

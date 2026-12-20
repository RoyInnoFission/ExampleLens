from common import *
import tarfile,quickjs,gzip
from analyze11 import group,transitions,performance,tables
from bank11 import norm
def replay(r,hashes,xs):
    a=W/'archives'/(r['key'].replace('/','--')+'.tgz')
    assert sha(a.read_bytes())==hashes[r['key']]
    with tarfile.open(a) as z:
        names=z.getnames()
        n=next('package/'+name for name in ['dist/js-joda.js','src/xdate.js','src/date-and-time.js','date-and-time.js','date-and-time.cjs','dist/index.cjs','dist/fecha.min.js','lib/fecha.umd.js','fecha.js','lib/fecha.js'] if 'package/'+name in names)
        code=z.extractfile(n).read().decode('utf-8-sig')
    def run(inputs):
        c=quickjs.Context();c.set_memory_limit(96*1024**2);c.set_time_limit(15)
        c.eval((H/'bridge_transfer.js').read_text())
        c.set('source',code)
        return json.loads(c.eval('execute('+json.dumps(r['pkg'])+',source,'+json.dumps(inputs)+')'))
    try:f=run(xs);b=run(xs[::-1])[::-1]
    except quickjs.JSException as e:return dict(status='adapter error',detail=str(e).splitlines()[0][:120])
    ops=sorted(set().union(*(set(x) for x in f+b)))
    if not ops:return dict(status='no operations')
    forward={op:[norm(x.get(op)) for x in f] for op in ops}
    diff={op:{str(i):norm(x.get(op)) for i,x in enumerate(b) if norm(x.get(op))!=forward[op][i]} for op in ops}
    return dict(status='ran',entry=n,forward=forward,reverse_differences={k:v for k,v in diff.items() if v})
def run():
    for f in ['transfer-design.json','holdout-lock.json']:verify(f)
    lock('adapter-lock.json',['holdout-lock.json','bridge_transfer.js','transfer11.py','analyze11.py'])
    rs=read('transfer-releases.json')
    by={};h=read('transfer-archives.json');xs=read('transfer-bank.json')['challenge']
    for r in rs:
        a=replay(r,h,xs);by[r['key']]=a
        if len(by)%10==0:print(len(by),r['key'],len(a.get('forward',{})),a['status'],flush=True)
    put('transfer-traces.json.gz',gzip.compress(enc(by),mtime=0))
    g=read('transfer-key.json');z=read('transfer-predictions.json')
    ch=list(transitions(rs,by,g));print('counts',Counter(v['status'] for v in by.values()),len(ch))
    save('transfer-changes.json',ch)
    if ch:write('transfer-changes.csv',ch)
    counts,probes=performance(z,g,rs,by)
    write('transfer-availability.csv',probes);write('transfer-metrics.csv',tables(counts))
    for x in group(ch):print(x)
if __name__=='__main__':run()

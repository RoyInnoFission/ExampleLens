"""Read only the verified bundle for the chosen entry. Never invoke npm install."""
from rounding import *
import tarfile,gzip
sys.path.append(str(W/'engine'))
import quickjs
entries={'big.js':['big.js'],'bignumber.js':['bignumber.js'],'number-precision':['build/index.umd.js','build/index.js'],
         'currency.js':['dist/currency.umd.js','dist/currency.js','currency.js'],'accounting':['accounting.js'],
         'accounting-js':['dist/accounting.umd.js','dist/index.js','lib/index.js'],'round-to':['index.js'],
         'dinero.js':['build/cjs/dinero.js','build/umd/dinero.js'],'numeral':['numeral.js']}
def run(r,h,x):
    if h=='skipped-size':return dict(status='size')
    path=W/'decimal-cache'/(r['key']+'.tgz')
    if sha(path.read_bytes())!=h:raise ValueError(path)
    with tarfile.open(path) as z:
        fn=next(('package/'+n for n in entries[r['pkg']] if 'package/'+n in z.getnames()),None)
        if not fn:return dict(status='entry')
        src=z.extractfile(fn).read().decode('utf-8-sig')
    if r['pkg']=='round-to' and 'export function roundTo(' in src:
        src=src.replace('export function','function')+'\nmodule.exports={roundTo};'
    def replay(xs):
        c=quickjs.Context();c.set_memory_limit(64*1024**2);c.set_time_limit(12)
        c.eval((H/'decimal.js').read_text());c.set('src',src)
        return json.loads(c.eval('measure('+json.dumps(r['pkg'])+',src,'+json.dumps(xs)+')'))
    try:a=replay(x);b=replay(x[::-1])
    except quickjs.JSException as e:return dict(status='adapter',info=str(e).splitlines()[0][:100])
    if not a or set(a)!=set(b):return dict(status='unsupported')
    values={k:[None if y==None else str(y) for y in v] for k,v in a.items()}
    rev={k:{str(j):None if v is None else str(v) for j,(u,v) in enumerate(zip(a[k],b[k][::-1],strict=True)) if u!=v} for k in a}
    return dict(status='ran',entry=fn,forward=values,reverse_differences=rev)
if __name__=='__main__':
    verify('decimal-lock.json');verify('decimal-design.json')
    lock('decimal-adapter.json',['decimal_run.py','decimal.js','decimal-lock.json'])
    h=read('decimal-hashes.json');xs=read('decimal-bank.json')['challenge'];traces={}
    for j,r in enumerate(read('decimal-releases.json')):
        traces[r['key']]=run(r,h[r['key']],xs)
        if j%25==0:print(j,r['key'],traces[r['key']]['status'],flush=True)
    put('decimal-traces.json.gz',gzip.compress(enc(traces),mtime=0))
    print(Counter(r['status'] for r in traces.values()))

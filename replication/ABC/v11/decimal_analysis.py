from rounding import *
from analyze11 import transitions,performance,tables,group
from robustness import sweep
import gzip
def evaluate():
    for n in ('decimal-design.json','decimal-lock.json','decimal-adapter.json'):verify(n)
    r=read('decimal-releases.json');z=json.loads(gzip.decompress((H/'decimal-traces.json.gz').read_bytes()))
    assert len(z)==len(r)
    x=read('decimal-bank.json');xs=x['pool']+x['challenge']
    g={m:[reference(p,m) for p in x['challenge']] for m in modes}
    p=read('decimal-predictions.json')
    g['NEAREST']=g['HALF_UP'];p['NEAREST']=p['HALF_UP']
    ch=list(transitions(r,z,g));gr=group(ch)
    save('money-changes.json',ch);save('money-groups.json',gr)
    counts,probes=performance(p,g,r,z)
    write('money-raw.csv',tables(counts));write('money-support.csv',probes)
    write('money-flow.csv',[dict(key=a['key'],pkg=a['pkg'],status=z[a['key']]['status'],modes=len(z[a['key']].get('forward',{})),
       unstable=sum(len(t) for t in z[a['key']].get('reverse_differences',{}).values())) for a in r])
    print(Counter((a['pkg'],z[a['key']]['status']) for a in r),flush=True)
    print('groups',len(gr),Counter(k['pkg'] for k in gr),flush=True)
    for k in gr[:18]:print(*list(k.values())[:6],flush=True)
    v=[engine(xs,f) for f in (dec,frac)];opt=read('decimal-optimum.json');out=[]
    for m,y in read('decimal-pool.json').items():
        for k,idx in [('exact',opt['indices']),('pair',opt['pair_indices']),('first',list(range(8))),('adaptive-fixed',p[m]['active'])]:
            for a in sweep(v,idx,y,g[m]):
                out.append(dict(task=m,policy=k,**a))
    write('money-stress.csv',out)
    for k in ['exact','pair','first','adaptive-fixed']:
        print(k,*[sum(r[n] for r in out if r['method']=='el11' and r['policy']==k) for n in ['n','always','ever_wrong']])
if __name__=='__main__':evaluate()

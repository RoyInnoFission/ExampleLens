from common import *
from bank11 import ops
import gzip
def same(a,b):
    return a is not None and b is not None and (a==b or math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-9))
def load_all():
    verify('runner-lock.json');verify('forecast-lock.json');verify('design.json')
    R=read('releases.json');by={}
    for name in dict.fromkeys(r['pkg'] for r in R):
        if (H/(name+'.json.gz')).exists():by.update(json.loads(gzip.decompress((H/(name+'.json.gz')).read_bytes())))
    return [r for r in R if r['key'] in by],by
def stable(z,op):
    bad=z['reverse_differences'].get(op,{})
    return [a if str(i) not in bad else None for i,a in enumerate(z['forward'][op])]
def transitions(rs,by,truth):
    for old,new in zip(rs,rs[1:]):
        if old['pkg']!=new['pkg'] or old['ver'].split('.')[0]!=new['ver'].split('.')[0] or old['t']>=new['t']:continue
        a,b=by[old['key']],by[new['key']]
        if a['status']!='ran' or b['status']!='ran':continue
        for op in sorted(a['forward'].keys()&b['forward'].keys()):
            x,y=stable(a,op),stable(b,op)
            for i,(o,f,g) in enumerate(zip(x,y,truth[op],strict=True)):
                if o is None or f is None or same(o,f):continue
                flag='repair' if same(f,g) and not same(o,g) else 'regression' if same(o,g) and not same(f,g) else 'other'
                yield dict(pkg=old['pkg'],before=old['ver'],after=new['ver'],op=op,index=i,old=o,new=f,expected=g,change=flag)
def performance(pred,truth,rs,by,allowed=lambda key,op:True):
    counts=defaultdict(Counter);probes=[]
    for r in rs:
        key=r['key'];a=by[key];pkg=r['pkg']
        if a['status']!='ran':continue
        for op in a['forward']:
            if not allowed(key,op):continue
            x=stable(a,op);t=truth[op]
            ok=[same(y,g) for y,g in zip(x,t)]
            ix=[j for j,y in enumerate(x) if y is not None]
            wr=[j for j in ix if not ok[j]];num=len(ix)
            probes.append(dict(pkg=pkg,key=key,op=op,available=num,missing=len(x)-num,wrong=len(wr)))
            for arm,z in pred[op]['predictions'].items():
                s=counts[pkg,arm]
                s['available']+=num;s['wrong']+=len(wr)
                s['issued']+=sum(z[j]!=None for j in ix)
                s['hit']+=sum(same(z[j],t[j]) for j in wr)
                s['mislead']+=sum(z[j]!=None and not same(z[j],t[j]) and not same(z[j],x[j]) for j in wr)
                s['false']+=sum(ok[j] and z[j]!=None and not same(z[j],t[j]) for j in ix)
    return counts,probes
def tables(counts):
    result=[]
    for arm in sorted(set(a for pkg,a in counts)):
        for pkg in ['all',*sorted(set(k for k,a in counts if a==arm))]:
            c=Counter()
            for (k,a),v in counts.items():
                if a==arm and pkg in (k,'all'):c.update(v)
            def ratio(x,y):return round(x/y,8) if y else ''
            result.append(dict(pkg=pkg,method=arm,**c,recall=ratio(c['hit'],c['wrong']),precision=ratio(c['hit'],c['hit']+c['false']+c['mislead']),
                fpr=ratio(c['false'],c['available']-c['wrong']),coverage=ratio(c['issued'],c['available'])))
    return result
def group(delta):
    g=defaultdict(list)
    for x in delta:g[x['pkg'],x['before'],x['after'],x['op']].append(x)
    out=[]
    for (pkg,a,b,op),ls in g.items():
        repairs=[r for r in ls if r['change']=='repair']
        if not repairs:continue
        example=repairs[0]
        out.append(dict(pkg=pkg,before=a,after=b,op=op,witnesses=len(repairs),regressions=sum(z['change']=='regression' for z in ls),index=example['index'],old=example['old'],answer=example['expected']))
    return out
def scan():
    R,by=load_all();g=read('challenge.json')
    ch=list(transitions(R,by,g));gr=group(ch)
    print(Counter(z['status'] for z in by.values()),Counter(x['pkg'] for x in gr),flush=True)
    if len(R)!=len(read('releases.json')):return
    write('changes.csv',ch);write('candidates.csv',gr)
    write('versions.csv',[dict(key=r['key'],pkg=r['pkg'],status=by[r['key']]['status'],tasks=len(by[r['key']].get('forward',{})),
          unstable=sum(map(len,by[r['key']].get('reverse_differences',{}).values()))) for r in R])
    counts,probes=performance(read('predictions.json'),g,R,by)
    write('raw-metrics.csv',tables(counts));write('availability.csv',probes)
if __name__=='__main__':scan()

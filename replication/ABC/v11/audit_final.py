"""Cross-check the optimizer using a per-signature calculation instead of packed masks."""
from common import *
from oracle11 import candidates,decode
from distance11 import vectors
from analyze11 import same,stable
from rounding import reference,modes
import numpy as np,gzip,time
def verify_opt(views,plan):
    v=vectors(views);n=len(v);m=len(v[0])-16
    subsets=np.array(list(itertools.combinations(range(16),8)),dtype=np.uint8)
    # Each source signature is treated separately. For each opponent, form the
    # subset of probes on which the two signatures differ and the distance test.
    losses=np.zeros(len(subsets),dtype=np.int32)
    selected=list(map(tuple,subsets)).index(tuple(plan['indices']))
    for i,a in enumerate(v):
        parts=defaultdict(int)
        for h,b in enumerate(v):
            if i==h:continue
            idx=tuple(j for j in range(16) if a[j]!=b[j])
            if len(idx)>10:continue
            parts[idx]|=sum(1<<j for j in range(m) if a[16+j]!=b[16+j])
        stuck=0
        for k,z in parts.items():
            if len(k)<3:stuck|=z
        state=np.zeros(len(subsets),dtype=object)
        for k,z in parts.items():
            if len(k)<3 or not z&~stuck:continue
            if k not in cache:
                flags=np.zeros(16,dtype=np.uint8);flags[list(k)]=1
                cache[k]=(flags[subsets].sum(axis=1)<3)
            active=cache[k]
            state[active]|=z&~stuck
        losses+=stuck.bit_count()+np.fromiter((int(b).bit_count() for b in state),dtype='i4')
    gain=m*n-losses
    assert int(gain.max())==int(gain[selected])==plan['guaranteed']
    assert plan['optimal_ties']==sum(gain==gain.max())
    assert plan['first']==gain[0] and plan['worst']==gain.min() and plan['median']==np.median(gain)
    print('Independent maximum',int(gain.max()),'over',len(gain),'choices',flush=True)
cache={}
def scores(prefix,banks,key,subjects,plans):
    predictions={};by={}
    for domain,b in banks.items():
        vs=candidates(domain,b['pool'],b['challenge'])
        d=plans[domain]
        if '--optima' in sys.argv:verify_opt(vs,d)
        for op,(kind,y) in subjects.items():
            if kind!=domain:continue
            known={i:y[i] for i in d['indices']}
            predictions[op]=decode(vs,known)[0]
    if prefix=='money':
        predictions['NEAREST']=predictions['HALF_UP']
        key['NEAREST']=key['HALF_UP']
    counters=defaultdict(Counter)
    if prefix=='old':files=[k+'.json.gz' for k in sorted({r['pkg'] for r in read('releases.json')})]
    else:files=['transfer-traces.json.gz' if prefix=='transfer' else 'decimal-traces.json.gz']
    for f in files:
        for name,t in json.loads(gzip.decompress((H/f).read_bytes())).items():
            if t['status']!='ran':continue
            c=counters[name.rsplit('@',1)[0]]
            c['releases']+=1
            for op in t['forward']:
                for z,y,p in zip(stable(t,op),key[op],predictions[op],strict=True):
                    if z is None:continue
                    c['n']+=1;c['issued']+=p!=None
                    if not same(z,y):
                        c['wrong']+=1;c['hit']+=same(y,p)
                        c['bad']+=int(p!=None and not same(p,z) and not same(p,y))
                    else:c['false']+=int(p!=None and not same(p,y))
    pooled=Counter()
    for c in counters.values():pooled.update(c)
    counters['all']=pooled
    print(prefix,dict(pooled),flush=True)
    fields='releases n issued wrong hit bad false'.split()
    return [dict(bank=prefix,pkg=k,**{a:v[a] for a in fields}) for k,v in counters.items()],predictions
def audit():
    for f in ('design.json','forecast-lock.json','runner-lock.json','transfer-design.json','holdout-lock.json','adapter-lock.json','decimal-design.json','decimal-lock.json','decimal-adapter.json'):verify(f)
    allrows=[]
    for s in ['transfer','old','money']:
        if s=='old':
            b=read('bank.json');key=read('challenge.json')
            subs={k:(readkind['kind'],read('pool.json')[k]) for k,readkind in read('predictions.json').items()}
            plans={k:read('bank-'+k+'-optimal.json') for k in b}
        else:
            kind='date' if s=='transfer' else 'round';tag='transfer' if s=='transfer' else 'decimal'
            b={kind:read(tag+'-bank.json')}
            key=read('transfer-key.json') if s=='transfer' else {m:[reference(x,m) for x in b[kind]['challenge']] for m in modes}
            subs={k:(kind,y) for k,y in read(tag+'-pool.json').items()}
            plans={kind:read('transfer-bank-date-optimal.json' if s=='transfer' else 'decimal-optimum.json')}
        data,pred=scores(s,b,key,subs,plans)
        allrows+=data
        if s=='old':
            counts=Counter()
            for row in rows('witnesses.csv'):
                p=pred[row['op']][int(row['index'])]
                if same(row['answer'],p):counts[row['id']]+=1
            print('Documented rows recovered',counts,flush=True)
            save('final-issue-counts.json',dict(counts))
        if s=='money':
            for m,r in read('decimal-predictions.json').items():assert pred[m]==r['predictions']['protected']
    write('final-summary.csv',allrows)
    print('Verified')
if __name__=='__main__':audit()

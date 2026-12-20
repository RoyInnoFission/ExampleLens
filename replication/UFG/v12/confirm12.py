"""Second runtime cross-check on all before/after witness inputs and clean controls."""
from base12 import *
from replay12 import one
from score12 import normalize
def confirm(d):
    check('method-lock.json');check('adapter-lock.json')
    sys.path.insert(0,str(d/'confirm'))
    mat=read('predictions.gz')
    out=[];obs={}
    for p in [r for r in rows('changes.csv') if int(r['fixed'])]:
        n=p['package'];op=p['op'];tag=op if n!='fraction.js' else 'math-'+op
        ids=[w['index'] for w in read('repairs.gz') if w['pkg']==n and w['op']==op and w['after']==p['after'] and w['before']==p['before']]
        assert len(ids)==int(p['fixed'])
        rr=read(n+'-archives.json');traces=read(n+'-observations.gz')
        a,b=[next(r for r in rr if r['ver']==p[z]) for z in ('before','after')]
        assert a['date']<b['date'] and rr.index(a)+1==rr.index(b)
        def old(r,i):
            t=traces[r['key']]['result'][op]
            return normalize(tag,mat[tag]['tests'][i],t['values'][i]) if str(i) not in t['different'] else None
        controls=[i for i,q in enumerate(mat[tag]['pred']['exact']) if q!=None and old(a,i)==q==old(b,i)][:20]
        frozen=ids+controls
        xs=[mat[tag]['tests'][i] for i in frozen]
        for r in (a,b):
            raw={tag:xs}
            if n=='diff':raw['diff']=xs
            if n=='fraction.js':raw.update({k:xs for k in mat if k.startswith('math-')})
            result=one(r,raw,d)
            if 'error' in result or 'error' in result['result'][op]:
                print(r['key'],str(result)[:150]);raise RuntimeError('control unavailable')
            z=result['result'][op]
            assert not z['different']
            assert [normalize(tag,x,v) for x,v in zip(xs,z['values'],strict=True)]==[old(r,i) for i in frozen]
            obs[r['key']+'_'+p['after']]=dict(indices=frozen,values=z['values'])
        out.append(dict(**p,controls=len(controls),replicated=len(ids)))
        print(n,p['after'],len(ids),len(controls),flush=True)
    save('confirmation.gz',obs);tab('confirmation.csv',out)
if __name__=='__main__':confirm(Path(sys.argv[1]))

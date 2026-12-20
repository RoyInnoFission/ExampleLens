"""Cross-check historical witnesses without trusting the original scoring summary."""
from base12 import *
from fractions import Fraction
def same(a,b):return enc(a)==enc(b)
def main():
    for n in ['method-lock','adapter-lock','record-lock','records-run-lock','unicode-lock']:check(n+'.json')
    evidence=read('evidence.json')
    obs=read('confirmation.gz');data=read('predictions.gz')
    groups=[];results=[];judged=read('repairs.gz')
    for ev in evidence:
        pkg=ev['pkg'];k=ev['after'];before=ev['before']
        rr=read(pkg+'-archives.json');idx=[r['ver'] for r in rr].index(k)
        assert idx and rr[idx-1]['ver']==before and rr[idx-1]['date']<rr[idx]['date']
        a,b=[obs[pkg+'@'+z+'_'+k] for z in (before,k)]
        assert a['indices']==b['indices']
        rows_=[w for w in judged if w['pkg']==pkg and w['before']==before and w['after']==k]
        assert len(rows_)+20==len(a['indices']) and rows_
        handles=Counter()
        for i,j in enumerate(a['indices']):
            u=a['values'][i];z=b['values'][i]
            if pkg=='fraction.js':
                x=data['math-pow']['tests'][j]
                expected=Fraction(x[0],x[1])**x[2]
                def passed(v):return int(v[0])*int(v[1])*expected.denominator==expected.numerator*int(v[2])
                def weak(v):return len(v)==3 and int(v[-1])!=0
            elif pkg=='earcut':
                rings=data['mesh']['tests'][j];points=sum(rings,[])
                def signed(r):
                    return sum((r[i-1][0]-p[0])*(p[1]+r[i-1][1]) for i,p in enumerate(r))
                target=abs(signed(rings[0]))-sum(abs(signed(r)) for r in rings[1:])
                def weak(v):return len(v)>0 and len(v)%3==0
                def passed(v):
                    if not weak(v) or any(i<0 or i>=len(points) for i in v):return False
                    return sum(abs(signed([points[i] for i in v[l:l+3]])) for l in range(0,len(v),3))==target
            elif pkg=='diff':
                dest=data['patch']['tests'][j]
                def passed(v):return same(v,dest)
                def weak(v):return all(type(t)==str and len(t)==len(y) for t,y in zip(v,dest))
            elif pkg=='js-yaml':
                target=data['yaml']['tests'][j]
                def passed(v):return same(v,target)
                def weak(v):return type(v)==str and len(v)==len(target)
            else:raise ValueError(pkg)
            assert passed(z)
            if i<len(rows_):
                assert rows_[i]['index']==j and not passed(u) and rows_[i]['new']==rows_[i]['predicted']
                handles['hit']+=1;handles['weak']+=int(not weak(u))
            else:assert passed(u)
        results.append(dict(study='F',package=pkg,before=before,after=k,group=pkg+'/'+ev['group'],fixed=len(rows_),detected=handles['hit'],
            secondary_agreed=len(rows_),source=ev['link'],explanation=ev['note']))
        groups.append((ev['group'],handles['weak']))
    print('Length or shape checks',sum(y for _,y in groups),len({g for g,y in groups if y}))
    gg=read('record-evidence.json');by=read('record-repairs.gz')
    alt=read('record-consumer.gz');xs=read('records.gz')['xs']
    rr=[z['key'] for z in read('record-archives.json')]
    assert len(alt)==len(by)*2
    for i,w in enumerate(by):
        expected=xs[w['index']][1]
        assert not same(alt[2*i],[expected]) and same(alt[2*i+1],[expected]) and w['hit']
    for z in gg:
        p,k=z['after'].split('@')
        assert rr.index(z['after'])==rr.index(z['before'])+1
        ids=[w for w in by if w['before']==z['before'] and w['after']==z['after']]
        assert ids and z['before_source_sha256']!=z['after_source_sha256']
        results.append(dict(study='G',package=p,before=z['before'].split('@')[1],after=k,group=z['group'],
            fixed=len(ids),detected=sum(w['hit'] for w in ids),secondary_agreed=len(ids),source=z['after_url'],explanation=z['explanation']))
    assert sum(q['fixed'] for q in results)==len(judged)+len(by)
    tab('evidence.csv',results)
    print('Transitions, groups, projects, inputs',len(results),len(set(r['group'] for r in results)),len(set(r['package'] for r in results)),sum(q['fixed'] for q in results))
    for n in ['flow.csv','record-flow.csv']:
        allrows=rows(n)
        for name,d in itertools.groupby(allrows,key=lambda r:r['key'].split('@')[0]):
            li=list(d);print(name,len(li),sum(z['state' if n=='flow.csv' else 'status']=='ran' for z in li),sum(int(z.get('stable',z.get('executed'))) for z in li),sum(int(z.get('wrong',z.get('exact'))) for z in li))
if __name__=='__main__':main()

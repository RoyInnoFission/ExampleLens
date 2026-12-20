"""All simulated labels are from the 16 training annotations, never archived library responses."""
from core import *
import itertools
def make():
    for n in ['forecast-lock','run-lock','forward-lock','second-engine']:check(n+'.json')
    raw=readfile('inputs.gz');gold=readfile('answers.gz');pred=readfile('forecasts.gz')
    em=readfile('emoji.gz');ep=readfile('emoji-forecast.gz');dr=readfile('drift.json')
    old=readfile('traces.gz');obs=readfile('forward-traces.gz')
    new=readfile('followup.json');rows=readfile('roster.json')+new
    indices={};metrics=[];per=[];trans=[];bad=[];stress=[];guards={};meta=[]
    for v in raw:
        chars=set(dr[v])
        for name,inputs in [('official',raw[v]),('emoji',em['inputs'])]:
            guards[v,name]=[not any(ord(c) in chars for c in s) for s in inputs]
    for v,r in list(pred.items())+[('emoji',ep)]:
        y=em['labels'] if v=='emoji' else gold[v]
        n=len(y) if v=='emoji' else len(y)//2
        for pol,s in r['stress'].items():
            vv=s['variants']
            stress.append(dict(edition=v,method=pol,n=n,patterns=s['transcripts'],
              always=sum(all(a[i]==y[i] for a in vv) for i in range(n)),
              ever_wrong=sum(any(a[i]!=None and a[i]!=y[i] for a in vv) for i in range(n))))
    tests={}
    for r in rows:
        k=r['key'];v=r['edition'];panel='E' if r in new else 'D'
        t=obs.get(k,{})
        status=t.get('error') or r['reason'] or 'ran'
        init=old.get(k,{}).get('error') or ('ran' if k in old else 'not attempted')
        per.append(dict(key=k,panel=panel,family=family(r['name']),lang=r['lang'],edition=v,first=init,final=status,unstable=len(t.get('reverse_delta',{}))))
        if status!='ran':continue
        if init=='ran':assert old[k]['forward']==t['forward'][:len(raw[v])]
        stable=[a if str(i) not in t['reverse_delta'] else None for i,a in enumerate(t['forward'])]
        size=len(raw[v])//2;m=em['n']
        assert len(stable)==2*size+(len(em['inputs']) if v>='15.1.0' else 0)
        for tag,inputs,labels,pp,idx,start,end in [
            ('official',raw[v],gold[v],pred[v],0,0,size),
            ('wrapped',raw[v],gold[v],pred[v],0,size,2*size),
            ('emoji',em['inputs'],em['labels'],ep,2*size,0,m),
            ('message',em['inputs'],em['labels'],ep,2*size,m,2*m),
            ('extend',em['inputs'],em['labels'],ep,2*size,2*m,len(em['inputs']))]:
            if idx>=len(stable):continue
            mask=guards[v,'emoji' if idx else 'official']
            y=labels[start:end];z=stable[idx+start:idx+end];xx=inputs[start:end]
            assert len(z)==len(y)==len(xx)
            forecasts={method:seq[start:end] for method,seq in pp['pred'].items()}
            forecasts['guard']=[a if b else None for a,b in zip(forecasts['exact'],mask[start:end])]
            common=dict(panel=panel,key=k,family=family(r['name']),lang=r['lang'],edition=v,subset=tag)
            tests[k,tag]=(xx,z,y,forecasts['guard'],forecasts['exact'])
            for j,(a,b,h,u) in enumerate(zip(z,y,forecasts['exact'],forecasts['guard'])):
                if a==None:continue
                if a!=b or (h!=None and h!=a):
                    bad.append(dict(**common,index=j,codepoints=' '.join(f'{ord(c):04X}' for c in xx[j]),actual=a,expected=b,exact=h,guard=u))
            for method,f in forecasts.items():
                assert len(f)==len(y)
                hits=fp=mis=given=wrong=avail=0
                for a,b,p in zip(z,y,f):
                    if a==None:continue
                    avail+=1;wrong+=a!=b
                    if p==None:continue
                    given+=1
                    if p!=a:
                        if b==p:hits+=1
                        elif a==b:fp+=1
                        else:mis+=1
                metrics.append(dict(**common,method=method,n=avail,missing=len(y)-avail,issued=given,wrong=wrong,hits=hits,false=fp,mislead=mis))
        for orig,wrap in [('official','wrapped'),('emoji','message')]:
            if (k,orig) not in tests:continue
            a=tests[k,orig];b=tests[k,wrap];n=violations=0
            for aa,bb in zip(a[1],b[1],strict=True):
                if None in (aa,bb):continue
                n+=1;expected='2,1,'+aa+',1,2' if orig=='official' else '1,1,1,1,'+aa+',1,1,1'
                violations+=expected!=bb
            meta.append(dict(key=k,panel=panel,lang=r['lang'],subset=orig,compared=n,violations=violations))
    for pkg in sorted({r['name'] for r in rows}):
        chain=sorted([r for r in rows if r['name']==pkg],key=lambda r:tuple(map(int,r['ver'].split('.'))))
        for a,b in zip(chain,chain[1:]):
            if a['date']>=b['date'] or a['ver'].split('.')[0]!=b['ver'].split('.')[0] or a['edition']!=b['edition']:continue
            for tag in ['official','wrapped','emoji','message','extend']:
                A=tests.get((a['key'],tag));B=tests.get((b['key'],tag))
                if A is None or B is None:continue
                assert A[0]==B[0] and A[2]==B[2]
                ids=[j for j,(u,w,y) in enumerate(zip(A[1],B[1],A[2])) if u!=None and u!=y and w==y]
                reg=sum(w!=None and u==y and w!=y for u,w,y in zip(A[1],B[1],A[2]))
                if ids or reg:trans.append(dict(pkg=pkg,before=a['ver'],after=b['ver'],edition=a['edition'],subset=tag,
                    repaired=len(ids),regressions=reg,guard_hits=sum(A[3][i]==A[2][i] for i in ids),
                    exact_hits=sum(A[4][i]==A[2][i] for i in ids),example=ids[0] if ids else ''))
    tab('flow.csv',per);tab('details.csv',metrics);tab('stress.csv',stress);tab('changes.csv',trans);tab('context.csv',meta)
    writefile('disagreements.gz',bad)
    sums=[]
    for scope in ('all','D','E','python','js',*sorted({r['family'] for r in metrics})):
        d=defaultdict(Counter)
        for r in metrics:
            if scope not in ('all',r['panel'],r['lang'],r['family']):continue
            d[r['subset'],r['method']].update({k:r[k] for k in ['n','missing','issued','wrong','hits','false','mislead']})
        for (tag,m),c in sorted(d.items()):
            sums.append(dict(scope=scope,subset=tag,method=m,**c))
            if m in ('guard','exact') and scope in ('all','E'):print(scope,tag,m,*c.values())
    tab('summary.csv',sums)
    print(Counter(r['final'] for r in per))
    print('Unstable',sum(r['unstable'] for r in per))
    print('Context',[(r['key'],r['subset'],r['violations']) for r in meta if r['violations']][:14])
if __name__=='__main__':make()

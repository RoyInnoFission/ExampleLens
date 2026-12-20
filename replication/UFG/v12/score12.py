from base12 import *
from fractions import Fraction
from polygons import check_mesh
from design12 import relations,qstr
from acquire import names
def normalize(group,x,a):
    if type(a)==dict:
        return None if a['status']=='threw' else ('unexpected',a['status'])
    if group=='mesh':return check_mesh(x,a)
    if group in ('diff','patch'):return enc(a).decode()
    if group.startswith('math-'):
        try:return qstr(Fraction(int(a[0])*int(a[1]),int(a[2])))
        except (ValueError,ZeroDivisionError):return ('unexpected','nonrational')
    return a if type(a)==str else ('unexpected','nonstring')
def weak(group,x,a):
    if group=='mesh':return type(a)==list and len(a)%3==0 and len(a)>0
    if group in ('diff','patch'):return type(a)==list and all(type(b)==str and len(b)==len(t) for b,t in zip(a,x))
    if group.startswith('math-'):return type(a)==list and len(a)==3 and a[-1]!='0'
    return type(a)==str and len(x)==len(a)
def process(name,bank):
    obs=read(name+'-observations.gz');rels=read(name+'-archives.json')
    assert set(obs)=={a['key'] for a in rels}
    ledger=[];witnesses=[];deltas=[];summary=defaultdict(Counter);prev=None;first=[]
    for r in rels:
        k=r['key'];t=obs[k];cur={};num=Counter()
        for op,record in t.get('result',{}).items():
            if 'error' in record:continue
            group=record['group'];b=bank[group]
            c=summary[op];c['versions']+=1;num['ops']+=1
            for j,(x,v) in enumerate(zip(b['tests'],record['values'],strict=True)):
                c['attempts']+=1
                if str(j) in record['different']:c['unstable']+=1;num['unstable']+=1;continue
                a=normalize(group,x,v)
                if a is None:c['threw']+=1;num['threw']+=1;continue
                y=relations(group,x)[0]
                c['stable']+=1;num['stable']+=1
                weakmiss=weak(group,x,v)
                c['weak']+=int(not weakmiss and a!=y);c['weak_fp']+=int(not weakmiss and a==y)
                c['wrong']+=int(a!=y);num['wrong']+=int(a!=y)
                for m,z in b['pred'].items():
                    p=z[j];c[m+'_issued']+=int(p!=None)
                    c[m]+=int(a!=y and p==y)
                    c[m+'_fp']+=int(a==y and p!=None and a!=p)
                    c[m+'_bad']+=int(p!=None and p!=a and p!=y and a!=y)
                cur[op,j]=a
                if a!=y and not any(z['op']==op and z['key']==k for z in first):
                    first.append(dict(key=k,op=op,index=j,source=b['source'][j],expected=str(y)[:70],observed=str(a)[:70]))
            if prev:
                rr,old=prev
                if rr['date']>=r['date'] or r['ver'].split('.')[0]!=rr['ver'].split('.')[0]:continue
                fixes=[];reg=[]
                for j,x in enumerate(b['tests']):
                    if (op,j) not in old or (op,j) not in cur:continue
                    y=relations(group,x)[0];a=old[op,j];z=cur[op,j]
                    if a!=y and z==y:fixes.append(j)
                    if a==y and z!=y:reg.append(j)
                if fixes or reg:
                    deltas.append(dict(package=name,before=rr['ver'],after=r['ver'],op=op,fixed=len(fixes),regressed=len(reg),
                        hit=sum(b['pred']['exact'][j]==relations(group,b['tests'][j])[0] for j in fixes),index=(fixes or reg)[0]))
                    for j in fixes:
                        witnesses.append(dict(pkg=name,before=rr['ver'],after=r['ver'],op=op,index=j,source=b['source'][j],
                            x=b['tests'][j],old=old[op,j],new=cur[op,j],predicted=b['pred']['exact'][j]))
        prev=(r,cur)
        ledger.append(dict(key=k,entry=t.get('entry',''),state=t.get('error') or ('ran' if num['ops'] else 'unsupported'),
                         **{s:num[s] for s in ['ops','stable','threw','unstable','wrong']}))
    print(name,Counter(r['state'] for r in ledger),[(k,c['stable'],c['wrong'],c['threw']) for k,c in summary.items()],flush=True)
    return ledger,first,deltas,witnesses,[dict(pkg=name,op=k,**c) for k,c in summary.items()]
def evaluate(names,save_results):
    check('adapter-lock.json');check('method-lock.json');bank=read('predictions.gz')
    results=list(zip(*(process(n,bank) for n in names)))
    ledger,first,deltas,witnesses,summary=[sum(r,[]) for r in results]
    if save_results:
        tab('flow.csv',ledger);tab('first.csv',first);tab('changes.csv',deltas)
        save('repairs.gz',witnesses)
        fields=list(dict.fromkeys(k for r in summary for k in r))
        tab('metrics.csv',[{k:r.get(k,0) for k in fields} for r in summary])
    else:
        for z in deltas:print(*z.values())
if __name__=='__main__':evaluate(sys.argv[1:] or names,len(sys.argv)==1)

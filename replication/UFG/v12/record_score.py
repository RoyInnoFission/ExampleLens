from records import *
def score():
    check('record-lock.json');check('records-run-lock.json')
    data=read('records.gz');raw=read('record-traces.gz')
    flow=[];changes=[];fixes=[];sample=[];prev=None
    for r in read('record-archives.json'):
        if r['pkg']=='jsonpointer':continue
        k=r['key'];tr=raw[k];c=Counter();states={};first=set()
        for j,val in enumerate(tr.get('forward',[])):
            if j in tr['unstable']:c['unstable']+=1;continue
            if val==None:c['unavailable']+=1;continue
            patch,own=val;a,b=data['xs'][j];truth=enc(b).decode()
            try:z=enc(run(a,patch)).decode();why='value'
            except (ValueError,KeyError,TypeError,IndexError):z=None;why='invalid'
            mismatch=z!=truth;states[j]=[z,why]
            c['executed']+=1
            if mismatch:
                c[why]+=1
                if why not in first:
                    sample.append(dict(key=k,index=j,kind=why,input=[a,b],ops=patch,observed=z));first.add(why)
            for m,pr in data['pred'].items():
                p=pr[j]
                c[m]+=int(mismatch and p==truth)
                c[m+'_fp']+=int(not mismatch and p!=None and p!=truth)
            if own:
                c['self_n']+=1
                incorrect=enc(own[0])!=enc(b)
                c['self_wrong']+=incorrect
                if incorrect and mismatch:c['both']+=1
                elif incorrect:c['self_only']+=1
                elif mismatch:c['independent_only']+=1
            else:c['self_missing']+=1
        if prev:
            p,before=prev
            if p['pkg']==r['pkg'] and p['date']<r['date'] and p['ver'].split('.')[0]==r['ver'].split('.')[0]:
                fixed=[];reg=[]
                for j in sorted(before.keys()&states.keys()):
                    y=enc(data['xs'][j][1]).decode()
                    if before[j][0]!=y and states[j][0]==y:fixed.append(j)
                    if states[j][0]!=y and before[j][0]==y:reg.append(j)
                if fixed or reg:
                    changes.append(dict(before=p['key'],after=k,fixed=len(fixed),regressions=len(reg),
                      invalid_fixed=sum(before[j][1]=='invalid' for j in fixed),sample=(fixed or reg)[0]))
                    for j in fixed:
                        fixes.append(dict(before=p['key'],after=k,index=j,kind=before[j][1],hit=data['pred']['exact'][j]==states[j][0]))
        prev=r,states
        flow.append(dict(pkg=r['pkg'],key=k,status=tr.get('error','ran'),**{a:c[a] for a in 'executed unstable unavailable value invalid exact exact_fp pair pair_fp first first_fp adaptive adaptive_fp self_n self_wrong both independent_only self_only self_missing'.split()}))
    tab('record-flow.csv',flow)
    if changes:tab('record-changes.csv',changes)
    save('record-repairs.gz',fixes);save('record-examples.gz',sample)
    for n,s in itertools.groupby(flow,key=lambda r:r['pkg']):
        l=list(s);print(n,len(l),sum(q['status']=='ran' for q in l),*[sum(q[j] for q in l) for j in list(l[0])[3:10]],flush=True)
    for z in changes:print(*z.values())
if __name__=='__main__':score()

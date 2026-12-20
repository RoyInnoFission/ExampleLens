"""Only source-adjudicated repairs enter the documented-fix analysis."""
from analyze11 import *
def evidence():
    rs,by=load_all();truth=read('challenge.json');pred=read('predictions.json')
    bank=read('bank.json');review=read('review.json')
    assert len({x['id'] for x in review})==len(review)
    names=sorted(pred['year']['predictions'])
    records=[];tests=[];alert_counts=defaultdict(Counter)
    for r in review:
        key=r['pkg']+'@'+r['after']
        pre=r['pkg']+'@'+r['before']
        for op in r['ops']:
            x,y=[stable(by[k],op) for k in (pre,key)]
            task=pred[op];inputs=bank[task['kind']]['challenge'];g=truth[op]
            idx=[i for i,(b,f,e) in enumerate(zip(x,y,g,strict=True)) if b!=None and not same(b,e) and same(f,e)]
            if r.get('years')=='low':idx=[i for i in idx if inputs[i][0]<100]
            if r.get('years')=='modern':idx=[i for i in idx if inputs[i][0]>=100]
            if r.get('leapday'):idx=[i for i in idx if inputs[i][1:3]==[2,29]]
            if r.get('months'):idx=[i for i in idx if inputs[i][1] in r['months']]
            if not idx:raise ValueError((r['id'],op))
            for j in idx:
                tests.append(dict(id=r['id'],pkg=r['pkg'],before=r['before'],after=r['after'],op=op,index=j,rank=task['order'].index(j)+1,
                    input=' '.join(map(str,inputs[j])),old=x[j],fixed=y[j],answer=g[j],prediction=task['predictions']['el11'][j],source=r['url']))
            for method,z in task['predictions'].items():
                ids=[j for j in idx if same(z[j],g[j])]
                records.append(dict(id=r['id'],pkg=r['pkg'],op=op,method=method,
                    count=len(idx),correct=len(ids),first=min((task['order'].index(j)+1 for j in ids),default=0)))
                c=alert_counts[method]
                c['opportunities']+=len(idx)
                for i in idx:
                    if z[i] is None:c['abstain']+=1
                    elif same(z[i],g[i]):c['correct']+=1
                    elif not same(z[i],x[i]):c['misleading']+=1
                    else:c['silent']+=1
                for side,zs in [('before',x),('after',y)]:
                    for i,val in enumerate(zs):
                        if not same(val,g[i]):continue
                        c[side+'_clean']+=1
                        if z[i]!=None:
                            c[side+'_issued']+=1
                            if not same(z[i],val):c[side+'_fp']+=1
    write('witnesses.csv',tests);write('by-operation.csv',records)
    totals=[];cases=[]
    for arm in names:
        c=alert_counts[arm]
        ranks=[]
        for item in review:
            sel=[x for x in records if x['method']==arm and x['id']==item['id']]
            first=min((x['first'] for x in sel if x['first']),default=0);ranks.append(first)
            cases.append(dict(id=item['id'],pkg=item['pkg'],method=arm,first=first,detected=int(bool(first)),correct=sum(x['correct'] for x in sel)))
        def rate(a,b):return round(a/b,8) if b else ''
        totals.append(dict(method=arm,fixes=len(review),detected=sum(bool(i) for i in ranks),
            at4=sum(0<i<=4 for i in ranks),at12=sum(0<i<=12 for i in ranks),
            recall=rate(sum(bool(i) for i in ranks),len(review)),witnesses=c['opportunities'],tp=c['correct'],
            bad=c['misleading'],silent=c['silent'],abstain=c['abstain'],correct_before=c['before_clean'],wrong_alerts=c['before_fp'],
            precision=rate(c['correct'],c['correct']+c['misleading']+c['before_fp']),
            fixed_clean=c['after_clean'],fixed_issued=c['after_issued'],fixed_alerts=c['after_fp'],fpr=rate(c['after_fp'],c['after_clean'])))
    write('documented.csv',totals);write('by-fix.csv',cases)
    print(len(tests),len(review))
    for a in totals:
        print(a['method'],a['at4'],a['at12'],a['detected'],a['precision'],a['fixed_alerts'])
if __name__=='__main__':evidence()

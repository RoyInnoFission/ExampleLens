"""Two-stage ranking from project-disjoint missed prefixes."""
from lens9 import *
from scipy.stats import rankdata
import lightgbm as lgb
def features(candidates,q):
    names=sorted(set(candidates),key=key)
    q=redact(q,names);signals0=signals(names,q);tokens=set(terms(q))
    doc=[set(terms(n)) for n in names];n=len(names)
    short=[re.split(r'::|[/\\]|\s+\(',x)[-1] for x in names]
    shortsets=[set(terms(x)) for x in short]
    df=Counter(t for row in doc for t in row)
    def rarity(row):return sum(sorted(math.log((n+1)/df[t]) for t in row))
    cols=[]
    for k in ('char','tfidf','bm25','idf','longest','rarity','regression'):
        a=signals0.get(k,np.zeros(n))
        cols.extend([a,1/rankdata(-a,method='average'),(a-a.min())/(np.ptp(a)+1e-9)])
    cols.extend([[len(r) for r in doc],[len(r&tokens) for r in doc],
        [len(x) for x in short],[len(r&tokens) for r in shortsets],
        [rarity(r&tokens) for r in shortsets],[sum(df[t]==1 for t in r&tokens) for r in doc],
        [sum(df[t]==1 for t in r) for r in doc],[len(tokens)]*n,[math.log(n)]*n])
    return names,np.asarray(cols,dtype=float).T,doc,tokens
def context(x,score,doc,tokens,chosen):
    order=rankdata(-score,method='average')
    cov=set().union(*(doc[j] for j in chosen))
    aux=[[score[i],1/order[i],float(len(chosen)),len(r-cov),len((r&tokens)-cov),
           max((len(r&doc[j])/max(1,len(r|doc[j])) for j in chosen),default=0)] for i,r in enumerate(doc)]
    return np.column_stack((x,aux))
def fit(groups):
    groups=[(x,y) for x,y in groups if len(set(y))>1]
    model=lgb.LGBMRanker(objective='lambdarank',metric='ndcg',lambdarank_truncation_level=10,
        n_estimators=65,learning_rate=.055,num_leaves=11,min_child_samples=20,reg_lambda=1.5,
        n_jobs=1,random_state=901,deterministic=True,force_col_wise=True,verbosity=-1)
    model.fit(np.vstack([x for x,y in groups]),np.concatenate([y for x,y in groups]),group=[len(y) for x,y in groups])
    return model.booster_
def build(out,labels):
    training=[]
    for k,row in sorted(out.items()):
        names,x,doc,q=features(row['candidates'],row['query'])
        y=np.asarray([int(n in set(labels[k])) for n in names])
        training.append((int(key(row['repo']),16)%5,x,y,doc,q))
    anchor=fit([(x,y) for _,x,y,d,q in training])
    missed=[]
    for fold in range(5):
        model=fit([(x,y) for i,x,y,d,q in training if i!=fold])
        for i,x,y,d,q in training:
            if i!=fold:continue
            sc=model.predict(x,num_threads=1)
            order=np.argsort(-sc,kind='stable')
            for cut in [1,3,6]:
                if len(y)<=cut or y[order[:cut]].any():continue
                rest=order[cut:]
                missed.append((context(x,sc,d,q,order[:cut])[rest],y[rest]))
    return anchor,fit(missed),len(missed)
def order9(x,doc,tokens,anchor,residual,protected=True,character=False,limit=32):
    sc=anchor.predict(x,num_threads=1)
    prior=np.argsort(-sc,kind='stable').tolist()
    chosen=[]
    for j in range(min(limit,len(sc))):
        if j==0 or protected and j%4!=3:
            nxt=next(i for i in prior if i not in chosen)
        else:
            values=x[:,0].copy() if character else residual.predict(context(x,sc,doc,tokens,chosen),num_threads=1)
            values[chosen]=-np.inf
            nxt=int(np.argmax(values))
        chosen.append(nxt)
        if protected:assert set(prior[:len(chosen)-len(chosen)//4])<=set(chosen)
    return chosen
def rank(candidates,q,anchor,residual):
    names,x,doc,tokens=features(candidates,q)
    result=schedule(names,q)
    order=np.argsort(-anchor.predict(x,num_threads=1),kind='stable')
    result['lightgbm']=[names[i] for i in order[:32]]
    for m,kw in [('protected',{}),('unprotected',{'protected':False}),('char_swap',{'character':True})]:
        picked=order9(x,doc,tokens,anchor,residual,**kw)
        result[m]=[names[i] for i in picked]
    return result

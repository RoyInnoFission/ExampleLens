"""Prefix scheduling using residual evidence under single-channel loss."""
import hashlib, re, math
from collections import Counter
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from rank_bm25 import BM25Okapi
CAP=32
def key(s):
    return hashlib.sha256(('examplelens9/'+s).encode()).hexdigest()
def terms(s):
    x=re.sub(r'([a-z])([A-Z])',r'\1 \2',s)
    x=re.sub(r'([A-Z])([A-Z][a-z])',r'\1 \2',x)
    return [w for w in re.findall('[a-z]+',x.lower()) if len(w)>1 and w not in ('test','tests','case','the','and','for','with','from','this','that')]
def redact(q,names):
    q='\n'.join(s for s in q[:40000].splitlines() if not re.search(r'(?i)traceback|^\s*(?:at |file ")|\btests?[\\/]|::test|failed\s+.*test',s))
    for x in set(names):
        if len(x)>=6 and x.lower() in q.lower():q=re.sub(re.escape(x),' ',q,flags=re.I)
    return q
def signals(names,query):
    texts=[' '.join(terms(x)) or 'emptyterm' for x in names]
    docs=[s.split() for s in texts];n=len(names)
    df=Counter(t for row in docs for t in set(row))
    rows={'longest':[len(x.split('::')[-1]) for x in names],
          'rarity':[sum(math.log((n+1)/df[t]) for t in set(row))/len(row)**.5 for row in docs],
          'regression':[int(bool(re.search('issue|regress|bug|ticket|fix|corner|edge|fail|exception|error|invalid|special|empty|null|missing|incorrect|break|crash',x.lower())))+int(bool(re.search('[0-9]{2,}',x))) for x in names]}
    query=terms(redact(query,names))
    if query:
        q=list(dict.fromkeys(query))
        rows['bm25']=BM25Okapi(docs).get_scores(q)
        for k,kw in [('tfidf',{}),('char',dict(analyzer='char_wb',ngram_range=(3,5)))]:
            t=TfidfVectorizer(sublinear_tf=True,**kw)
            d=t.fit_transform(texts)
            rows[k]=(d@t.transform([' '.join(query)]).T).toarray().ravel()
        rows['idf']=[sum(math.log((n+1)/df[t]) for t in set(row).intersection(q)) for row in docs]
    return {k:np.asarray(x,dtype=float) for k,x in rows.items()}
def robust(a):
    """a is a nonnegative matrix with one active channel per column."""
    return (a.sum(axis=1)-a.max(axis=1))/max(1,a.shape[1]-1) if a.shape[1]>1 else a[:,0]
def quality(a):
    # Average ordinary and pessimistic support. Keep a small immediate reward
    # for a high ranked candidate even when an expert's need is covered.
    return (a.mean(axis=1)+robust(a))/2
def portfolio(a,k,*,nominal=False,static=False):
    p=a*a
    floor=(p.mean(axis=1) if nominal else quality(p))
    left=np.ones(p.shape[1]);order=[]
    for _ in range(min(k,len(a))):
        gain=.55*floor+.45*(p@left)/p.shape[1]
        gain[order]=-1
        j=int(gain.argmax());order.append(j)
        if not static:left*=1-p[j]
    return order
def schedule(candidates,query='',cap=CAP):
    names=sorted(set(candidates),key=key)
    if not names:return {}
    rows=signals(names,query)
    def top(z):return np.argsort(-z,kind='stable')
    def take(ix):return [names[j] for j in ix[:cap]]
    result={k:take(top(z)) for k,z in rows.items()}
    result['alphabetical']=sorted(names)[:cap]
    active={k:(z-z.min())/(z.max()-z.min()) for k,z in rows.items() if z.max()>z.min()+1e-12}
    if not active:active={'flat':np.zeros(len(names))}
    a=np.stack(list(active.values()),axis=1)
    # Rank ties are averaged. Strict voting gives each channel one vote
    # only at its unique maximum. A winner surviving one channel loss goes first.
    from scipy.stats import rankdata
    ranks=rankdata(-a,axis=0,method='average')
    vote=(ranks==1).sum(axis=1)
    rrf=(1/(60+ranks)).sum(axis=1)
    result['rrf']=take(top(rrf))
    j=int(vote.argmax())
    if len(names)>1 and vote[j]>1+np.delete(vote,j).max():rrf[j]+=len(rows)+1
    result['strict_first']=take(top(rrf))
    for k,opts in [('examplelens9',{}),('nominal',dict(nominal=True)),('static',dict(static=True))]:
        result[k]=take(portfolio(a,cap,**opts))
    return result
def infer9(bits,answers,loss=.5):
    """Exact worst-case lead over any rival after removing zero/one row
    and discounting at most one family's remaining weight by loss."""
    if not 0<=loss<=1 or not bits or not bits[0] or len(bits)!=len(answers) or any(len(b)!=len(bits[0]) for b in bits):raise ValueError('input')
    def tally(skip):
        groups=Counter();maxima=Counter()
        for b,y in zip(bits,answers):
            if y is None:continue
            w=1+sum(b)-(b[skip] if skip is not None else 0)
            groups[y]+=w;maxima[y]=max(maxima[y],w)
        return groups,maxima
    counts,_=tally(None)
    if not counts:return None
    y=counts.most_common(1)[0][0]
    if answers.count(y)<2:return None
    for i in [None,*range(len(bits[0]))]:
        s,h=tally(i)
        if s[y]-loss*h[y]<=max((v for k,v in s.items() if k!=y),default=0):return None
    return y

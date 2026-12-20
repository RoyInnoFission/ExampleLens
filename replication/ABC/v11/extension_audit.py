"""Post-study extension. Choose ONE more label by protected cells alone.
The all-16 result is a ceiling for any non-repeating policy with this dictionary.
"""
from common import *
from oracle11 import candidates,vectors

def compile_bank(v):
    m=len(v[0])-16;allbits=(1<<m)-1
    adj=[[] for _ in v]
    for i,j in itertools.combinations(range(len(v)),2):
        mask=sum(1<<k for k in range(16) if v[i][k]!=v[j][k])
        diff=sum(1<<k for k in range(m) if v[i][k+16]!=v[j][k+16])
        adj[i].append((mask,diff));adj[j].append((mask,diff))
    def score(ix,r=2):
        bits=sum(1<<k for k in ix)
        ans=[]
        for edges in adj:
            ok=allbits
            for mask,diff in edges:
                if (bits&mask).bit_count()<=r:ok&=~diff
            ans.append(ok)
        return ans
    return score

def evaluate():
    from rounding import reference
    out=[]
    for d,n,plan,gold,train in [('A',read('bank.json')['date'],read('bank-date-optimal.json'),read('challenge.json'),read('pool.json')),
        ('B',read('transfer-bank.json'),read('transfer-bank-date-optimal.json'),read('transfer-key.json'),read('transfer-pool.json')),
        ('C',read('decimal-bank.json'),read('decimal-optimum.json'),{},read('decimal-pool.json'))]:
        v=vectors(candidates('round' if d=='C' else 'date',n['pool'],n['challenge']))
        score=compile_bank(v);count=lambda ls:sum(b.bit_count() for b in ls)
        ix=plan['indices']
        extra=max((j for j in range(16) if j not in ix),key=lambda j:count(score(ix+[j])))
        masks=defaultdict(list)
        if d=='A':
            for w in rows('witnesses.csv'):masks[w['op']].append(int(w['index']))
        if d=='C':
            gold={op:[reference(x,op) for x in n['challenge']] for op in train}
            for w in read('money-changes.json'):
                if w['change']=='repair':masks['HALF_UP'].append(w['index'])
        tasks={op:v.index(tuple(y+gold[op])) for op,y in train.items() if d!='A' or op in masks}
        before=None
        for indices in [ix,ix+[extra],list(range(16))]:
            robust=score(indices);clean=score(indices,1)
            if before:assert all((a&b)==a for a,b in zip(before,robust))
            else:assert count(robust)==plan['guaranteed']
            before=robust
            def metric(vals,restrict):
                if restrict:return sum((vals[h]>>j)&1 for k,h in tasks.items() for j in masks[k])
                return count([vals[h] for h in tasks.values()])
            row=dict(panel=d,budget=len(indices),extra=extra,objective=count(robust),tasks=len(tasks),
                clean=metric(clean,False),always=metric(robust,False),repair_n=sum(map(len,masks.values())),
                repair_clean=metric(clean,True),repair_always=metric(robust,True))
            print(*row.values(),flush=True);out.append(row)
    write('extension-audit.csv',out)
if __name__=='__main__':evaluate()

"""Exact, no-sampling sensitivity at the affected inputs. Does not feed outcomes into selection."""
from design12 import *
from records import signatures
def main():
    d=read('predictions.gz');xs=read('records.gz')
    d['record']=dict(pool=xs['pool'],tests=xs['xs'],plan=xs['plan'])
    groups=defaultdict(list)
    for w in read('repairs.gz'):
        name='math-pow' if w['op']=='pow' else w['op']
        groups[name].append(w['index'])
    groups['record']=[w['index'] for w in read('record-repairs.gz')]
    tbl=[]
    for name,ids in groups.items():
        z=d[name]
        examples=z['pool']+z['tests']
        rules=list(dict.fromkeys(zip(*[signatures(x) if name=='record' else relations(name,x) for x in examples])))
        h=rules[0]
        for policy,ix in [('exact',z['plan']['indices']),('pair',z['plan']['pair_indices']),('first',list(range(8)))]:
            y=[h[i] for i in ix];combos=[y]
            for i,j in enumerate(ix):
                for a in sorted({r[j] for r in rules}|{'[unseen answer]'}):
                    if a!=y[i]:combos.append(y[:i]+[a]+y[i+1:])
            always=set(ids);bad=set()
            for q in combos:
                survivors=[r for r in rules if sum(r[j]!=a for j,a in zip(ix,q))<=1]
                assert h in survivors
                always={j for j in always if all(r[j+16]==h[j+16] for r in survivors)}
            nearest_bad=set()
            for q in combos:
                ds=[sum(r[j]!=a for j,a in zip(ix,q)) for r in rules]
                candidates=[r for r,s in zip(rules,ds) if s==min(ds)]
                nearest_bad.update(j for j in set(ids) if any(r[j+16]!=h[j+16] for r in candidates))
            bound={j for j in set(ids) if all(r[j+16]==h[j+16] or sum(r[k]!=h[k] for k in ix)>=3 for r in rules)}
            assert bound==always
            tbl.append(dict(task=name,method=policy,transcripts=len(combos),occurrences=len(ids),unique_inputs=len(set(ids)),robust=sum(i in always for i in ids),nearest_tie_exposure=sum(i in nearest_bad for i in ids)))
    tab('repair-robustness.csv',tbl)
    for r in tbl:
        if r['method']=='exact':print(*r.values())
if __name__=='__main__':main()

"""Audit recorded outcomes independently of search order and emit per-mutant table."""
import csv,statistics as stats,collections
from panel import ROOT,OUT,PROJECTS,MUTANTS,sha,json
from history_mine import lock

def read(n):return json.loads((OUT/(n+'.json')).read_text())
def verify():
    assert read('historical-lock')==lock()
    assert len(read('historical-scores')['cases'])==14
    lens=read('lens')
    g=read('generated')
    am=read('ampyfier')
    assert g['runs']['-1']==g['runs']['-2']
    for k,v in g['scores'].items():
        nodes=[n for n,x in g['runs']['-1'].items() if n.startswith(k) and x=='passed']
        assert len(nodes)==v['passed']
        assert v['killed']==[i for i in range(27) if any(g['runs'][str(i)][n]=='failed' for n in nodes)]
    assert len(lens)==len(MUTANTS)==27
    assert [len(am[k]['stable']) for k in ('original','amplified')]==[49,95]
    assert all(a['first']==a['second'] for a in am.values())
    baselines={k:read('suite-'+k+'--1') for k in PROJECTS}
    assert all(v['code']==0 for v in baselines.values())
    records=[]
    for i,(project,f,o,v) in enumerate(MUTANTS):
        baseline=baselines[project]['outcomes']
        altered=read('suite-'+project+'-'+str(i))
        assert altered['code'] in [0,1] and altered['outcomes'].keys()==baseline.keys()
        hit=any(b=='passed' and altered['outcomes'][n]=='failed' for n,b in baseline.items())
        x=lens[i]
        assert x['mutation']==list(MUTANTS[i])
        distances=[sum(a!=b for a,b in zip(x['input'],y)) for y,(a,b) in zip(x['args'],x['values']) if a!=b]
        if x['base'][0]!=x['base'][1]:distances.append(0)
        assert min(distances)==x['mincost']==sum(a!=b for a,b in zip(x['input'],x['chosen']))
        node=f'generated/test_lens.py::test_default_{i}'
        assert g['runs']['-1'][node]=='passed' and g['runs'][str(i)][node]=='failed'
        flags={}
        for seed in range(7219,7224):
            for folder in ('generated','typed'):
                flags[folder+str(seed)]=int(i in g['scores'][f'{folder}/{seed}/']['killed'])
            flags['calls'+str(seed)]=int(read('budget')[str(seed)]['trials'][i]['hit']!=None)
        if project=='thefuzz':assert bool(am['original']['kills'][str(i)])==hit
        records.append(dict(id=i,project=project,wrapper=f,option=o,changed_to=v,developer=int(hit),
            archived=int(bool(am['amplified']['kills'][str(i)])) if project=='thefuzz' else '',
            lens_calls=x['hit']+1,min_edits=x['mincost'],generic_calls=x['unranked']+1 if x['unranked']!=None else '',
            **flags))
    with (OUT/'panel.csv').open('w',newline='') as out:
        writer=csv.DictWriter(out,fieldnames=records[0]);writer.writeheader();writer.writerows(records)
    print('seed + edits',collections.Counter(r['lens_calls'] for r in records))
    for k in PROJECTS+['total']:
        rows=[r for r in records if k=='total' or r['project']==k]
        print(k,'developer',sum(r['developer'] for r in rows),'pynguin',*[ [sum(r[d+str(s)] for r in rows) for s in range(7219,7224)] for d in ('generated','typed','calls')])
        for b in [4,5]:
            values=[sum((lens[r['id']]['uniform'][j] if lens[r['id']]['uniform'][j]!=None else 9)<b for r in rows) for j in range(30)]
            print('cap',b,'lens',sum(r['lens_calls']<=b for r in rows),'generic',sum((r['generic_calls'] or 9)<=b for r in rows),'random',round(stats.mean(values),3),min(values),max(values))
    print('typed union',sum(any(r['typed'+str(s)] for s in range(7219,7224)) for r in records))
    print('replay checks passed')
if __name__=='__main__':verify()

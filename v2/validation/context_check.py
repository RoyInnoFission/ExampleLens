"""Post-score receiver audit. Author-written minimal reconstructions only."""
from pathlib import Path
import numpy as np,pandas as pd,json
E=Path(__file__).parent/'evidence'
records=json.loads((E/'historical-scores.json').read_text())['cases']
out=[]
for i,r in enumerate(records):
    row=dict(index=i,instance=r['id'],pair=r['pair'])
    if 'add_newdocs' in r['path']:
        row['disposition']='documentation signature in a string'
    elif r['id'].endswith('-25182'):
        assert r['api']=='self.nunique' and r['option']=='dropna'
        row['disposition']='Series.is_unique predicate'
        row['probes']=[]
        for seed,c in zip([[1,2,3,4],[2]*4,[0,1,0,1]],r['cases']):
            assert c['lens']==1
            witness=pd.Series([np.nan,*seed[1:]])
            a,b=witness.nunique(),witness.nunique(dropna=False)
            before,after=bool(a==len(seed)),bool(b==len(seed))
            assert a!=b and after==bool(witness.is_unique)
            row['probes'].append(dict(seed=seed,replace_first='NaN',counts=[a,b],predicate=[before,after]))
    elif r['id'].endswith('-4054'):
        assert r['option']=='how'
        row['disposition']='DataFrame, incorrect receiver in locked reconstruction'
        df=pd.DataFrame([[1.,2.],[3.,4.]])
        assert df.dropna().equals(df.dropna(how='all'))
        df.iloc[0,0]=np.nan
        row['retained_rows']=[len(df.dropna().reset_index()),len(df.dropna(how='all').reset_index())]
        assert row['retained_rows']==[1,2]
    elif r['id'].endswith('-9779'):
        row['disposition']='masked-array diagonal, incompatible with inferred pandas'
        x=np.ma.array(np.arange(8).reshape(2,2,2))
        diagonal=x.diagonal(axis1=0,axis2=1).filled(0)
        row['trace']=[int(diagonal.sum(axis=None)),diagonal.sum(axis=-1).tolist()]
        assert np.array_equal(row['trace'][1],x.trace(axis1=0,axis2=1))
    elif r['id'].endswith('-17621'):
        row['disposition']='groupby excluded by locked adapter'
        x=pd.Series([1.,2.,3.],index=['b','a','b'])
        row['group_order']=[x.groupby(level=0).sum().index.tolist(),x.groupby(level=0,sort=False).sum().index.tolist()]
        assert row['group_order']==[['a','b'],['b','a']]
    else:raise AssertionError(r['id'])
    out.append(row)
assert sum(a!=b for row in out for p in row.get('probes',[]) for a,b in [p['predicate']])==1
(E/'receiver-audit.json').write_text(json.dumps(out,indent=1))
print('14 records checked, one propagated contrast')

"""Post-hoc bridge to released defects. Only valid, accepted fixed-version inputs
are eligible. Hand-written adapters were chosen after seeing the historical fixes.
A version difference is a candidate for review, not automatic evidence of a defect.
"""
import sys,json,subprocess,warnings
from pathlib import Path

def worker(which):
    sys.path[:0]=['.history/fixed','.history/old'] if which=='fixed' else ['.history/old']
    import numpy as np, pandas as pd
    warnings.simplefilter('ignore')
    def dates(x):
        return pd.DatetimeIndex([pd.NaT if np.isnan(a) else pd.Timestamp("2020-01-01")+pd.Timedelta(days=a) for a in x])
    def unique(x):
        i=dates(x)
        _=i.is_monotonic_increasing
        return bool(i.is_unique)
    def years(x,utc):
        items=[None if np.isnan(a) else f'{int(a):04d}-01-01' for a in x]
        return pd.Series(items,dtype='datetime64[s, UTC]' if utc else 'datetime64[s]').dt.year.fillna(-1).tolist()
    def summarise(f,x):
        try:return dict(ok=True,v=f(x))
        except Exception as e:return dict(ok=False,v=type(e).__name__)
    calls={
        '55113':lambda x:pd.Index(x).difference([]).fillna(-999).tolist(),
        '55755':unique,
        '56427':lambda x:pd.Series(dates(x).tz_localize('UTC')).isin([pd.NaT]).tolist(),
        '56573':lambda x:int(pd.DataFrame({'a':range(len(x))},index=x).stack(future_stack=True).index.get_level_values(0).isna().sum()),
        '20712':lambda x:pd.Series([1,2,3],index=dates(x).sort_values()).rolling('2D',closed='left').sum().fillna(-1).tolist(),
        '54620':lambda x:years(x,True),
        '55756':lambda x:years(x,False),
        '51929':lambda x:pd.DataFrame({'k':[i for i in x if i>0],'x':0}).merge(pd.DataFrame({'k':[1.],'y':[2]}),on='k').columns.tolist()
    }
    batches=json.load(sys.stdin)
    print(json.dumps({k:[summarise(calls[k],np.array(x,float)) for x in values] for k,values in batches.items()},
                     allow_nan=False))

def run():
    from types import SimpleNamespace
    from search import domain,edit,plan,baselines
    import numpy as np
    settings={
        '55113':('ties',[1,2,3]),'55755':('missing',[1,2,2]),'56427':('missing',[1,2,3]),
        '56573':('missing',[1,2,3]),'20712':('ties',[0,1,2]),'54620':('boundary',[2000,2001,2261]),
        '55756':('boundary',[2000,2001,2261]),'51929':('axis',[1,0,-1])}
    batches={}
    plans={}
    for k,(rule,values) in settings.items():
        v=np.array(values,float)
        pairs,letters=domain(v)
        batches[k]=[v.tolist()]+[[None if np.isnan(a) else a for a in edit(v,p,letters)] for p in pairs]
        plans[k]={'lens':[plan(SimpleNamespace(option='input',rule=rule),v,pairs)],
                  'lexical':[list(range(len(pairs)))],
                  'random':[dict(baselines(pairs,s))['random'] for s in range(7219,7249)]}
    def execute(which):
        return json.loads(subprocess.check_output([sys.executable,'-B',__file__,which],
                          input=json.dumps(batches),text=True))
    a,b=execute('old'),execute('fixed')
    records=[]
    for k,arms in plans.items():
        differences=[fixed['ok'] and old!=fixed for old,fixed in zip(a[k],b[k])]
        def first(order):
            return next((i for i in order[:4] if differences[i+1]),None)
        scores={name:sum(first(o)!=None for o in runs)/len(runs) for name,runs in arms.items()}
        hit=first(arms['lens'][0])
        item=dict(issue=k,rule=settings[k][0],baseline=differences[0],eligible=a[k][0]['ok'] and a[k][0]==b[k][0],
                  hits=scores,input=batches[k][0],any_difference=any(differences[1:]))
        if hit is not None:item.update(witness=batches[k][hit+1],old=a[k][hit+1],fixed=b[k][hit+1])
        records.append(item)
        print(item)
    Path('results/history-transfer.json').write_text(json.dumps(records,indent=2))

if __name__=='__main__':
    if len(sys.argv)>1:worker(sys.argv[1])
    else:run()

"""Hand-derived behavioural checks from pandas 2.2.0 release notes.
These are illustrative fixed-version checks, never attributed to automatic generation.
Run with --run to launch isolated old and fixed interpreters.
"""
import sys, json, subprocess, warnings
from pathlib import Path

if __name__=='__main__' and sys.argv[1:]==['--run']:
    records=[]
    for version in ('old','fixed'):
        output=subprocess.check_output([sys.executable,'-B',__file__,version],text=True)
        records.append(json.loads(output))
    before,after=records
    assert before['version']=='2.1.4' and after['version']=='2.3.3'
    assert before['numpy']==after['numpy']=='1.26.4'
    rows=[]
    for a,b in zip(before['results'],after['results'],strict=True):
        assert a[:3]==b[:3]
        rows.append(dict(issue=a[0],check=a[1],expected=a[2],old=a[3],fixed=b[3],
                         status='reproduced' if not a[4] and b[4] else 'both passed' if a[4] and b[4] else 'unconfirmed'))
    Path('results/history.json').write_text(json.dumps(rows,indent=2))
    for r in rows:print(r['issue'],r['status'],r['old'],r['fixed'])
    sys.exit()

def probes(pd,np):
    from decimal import Decimal
    from datetime import timedelta
    D,S,I,T=pd.DataFrame,pd.Series,pd.Index,pd.Timestamp
    def dates():
        return pd.date_range('2020-01-01',periods=3,freq='D').as_unit('s')
    def unique():
        i=pd.DatetimeIndex([pd.NaT,'2020-01-02','2020-01-02'])
        _=i.is_monotonic_increasing
        return i.is_unique
    def refloat():
        v=[1490195805.433502,1.1,1.234567891]
        return list(pd.to_datetime(v,unit='s'))==[T(x,unit='s') for x in v]
    def mode():
        return S([2,1,None],dtype='Int64').mode(dropna=False).dropna().tolist()
    def invalidmerge():
        return D({'a':[T('2020-01-01')]}).merge(D({'a':[pd.Timedelta(1)]})).shape
    def rolled():
        idx=pd.DatetimeIndex(['2020-01-01']*2+['2020-01-02'])
        return S([1,2,3],index=idx).rolling('2D',closed='left').sum().fillna(-1).tolist()
    def iso():
        return pd.Interval(T('2020-01-01 12:00',tz='UTC'),T('2020-01-02 12:00',tz='UTC'))
    def group():
        return S([1,2,2]).groupby([2,1,1],sort=False).value_counts(sort=False).index.get_level_values(0).tolist()
    def dec():
        return S([1,2,3]).groupby([Decimal(2),np.nan,Decimal(1)],sort=True).sum().tolist()
    def pivot():
        obj=D({'k':['a','b'],'v':[1,2],'w':[1,2]})
        return obj.rename(columns={'w':3}).pivot_table(index='k',columns=3,values='v',aggfunc='sum',margins=True).loc['All','All']
    def customlabel():
        return D({'one':[1,2]}).melt(var_name=3).columns.tolist()
    def unobserved():
        return S([1.,2.]).groupby(pd.Categorical(['A','A'],categories=['A','B']),observed=False).transform('idxmin').tolist()
    return [
        (55813,'dayfirst with timezone',2,lambda:pd.DatetimeIndex(['02/01/2020'],dayfirst=True,tz='UTC')[0].day),
        (56427,'timezone missing match',[True],lambda:S([pd.NaT],dtype='datetime64[ns, UTC]').isin([pd.NaT]).tolist()),
        (56117,'shift preserves seconds','s',lambda:dates().shift(1).unit),
        (55238,'union mixed units',True,lambda:isinstance(dates().tz_localize('UTC').union(dates().as_unit('ms').tz_localize('UTC')),pd.DatetimeIndex)),
        (55755,'missing first uniqueness',False,unique),
        (56158,'round seconds with NaT',True,lambda:S([T('2001-01-01'),pd.NaT],dtype='datetime64[s]').dt.round('D').isna().iloc[1]),
        (56208,'offset minute ISO unit','s',lambda:T('2023-01-01T10:11+02:00').unit),
        (55583,'week addition seconds',8,lambda:(dates()+pd.offsets.Week(1))[0].day),
        (55608,'business offset hour',1,lambda:(dates()+pd.offsets.BusinessDay(offset=timedelta(hours=1)))[0].hour),
        (55595,'offset microseconds',1,lambda:(dates().as_unit('us')+pd.DateOffset(microseconds=1))[0].microsecond),
        (54620,'long-range UTC second dtype',2500,lambda:S(['2500-01-01'],dtype='datetime64[s, UTC]').iloc[0].year),
        (56004,'mixed numeric seconds',1,lambda:S([1,2.0],dtype='datetime64[s]').iloc[0].second),
        (55756,'long-range datetime seconds',2500,lambda:S(['2500-01-01'],dtype='datetime64[s]').iloc[0].year),
        (56051,'parse non-ISO nanoseconds',789,lambda:T('January 1, 2024 12:00:00.123456789').nanosecond),
        (55737,'trailing zeros resolution','us',lambda:T('2023-01-01 12:34:56.123000').unit),
        (56037,'float unit conversion',True,refloat),
        (55398,'zero versus false',0.0,lambda:S([0.,1.]).replace(False,3.).iloc[0]),
        (55015,'interval UTC representation',True,lambda:'+00:00' in repr(iso())),
        (47772,'datetime intervals vs integers',[-1],lambda:pd.IntervalIndex.from_breaks(dates().as_unit('ns')).get_indexer([dates()[1].value]).tolist()),
        (55113,'unique difference',[1],lambda:I([1,1]).difference([]).tolist()),
        (54234,'unobserved idxmin',[0,0],unobserved),
        (55951,'groupby unsorted counts',[2,1],group),
        (55958,'frequency retains seconds','s',lambda:S([1,2,3],index=dates()).asfreq('D').index.unit),
        (54847,'decimal sort with missing',[3,1],dec),
        (20712,'rolling left duplicates',[-1.,-1.,3.],rolled),
        (56455,'datetime timedelta merge','ValueError',invalidmerge),
        (51929,'empty merge order',['k','x','y'],lambda:D(columns=['k','x']).merge(D({'k':[1],'y':[2]}),on='k').columns.tolist()),
        (55948,'nonstring melt label',[3,'value'],customlabel),
        (26568,'numeric pivot margin',3,pivot),
        (56573,'stack preserves missing index',1,lambda:D({'a':[1,2]},index=[np.nan,1]).stack(future_stack=True).index.get_level_values(0).isna().sum()),
        (55765,'describe percentile label',True,lambda:'99.999%' in S([1,2]).describe(percentiles=[.99999]).index),
        (56101,'cut bins preserve resolution','s',lambda:pd.cut(dates(),2,retbins=True)[1].unit),
        (54964,'timezone bins','ValueError',lambda:str(pd.cut(dates().tz_localize('UTC'),dates()))),
        (55609,'weekly frequency seconds','W-WED',lambda:pd.infer_freq(pd.date_range('2020-01-01',periods=4,freq='7D').as_unit('s'))),
        (55009,'raw apply arguments',[4,5],lambda:D([[1,2]]).apply(lambda a,b:a[0]+b,raw=True,args=(3,)).tolist()),
        (55683,'dictionary row ordering',['b','a'],lambda:D.from_dict({'x':{'b':1,'a':2}}).index.tolist()),
        (56478,'sort columns ignore labels',[0,1],lambda:D([[0,1]],columns=['b','a']).sort_index(axis='columns',ignore_index=True).columns.tolist())
    ]

if __name__=='__main__':
    sys.path[:0]=['.history/fixed','.history/old'] if sys.argv[1]=='fixed' else ['.history/old']
    import pandas as pd, numpy as np
    warnings.simplefilter('ignore')
    rows=[]
    for issue,label,expected,fn in probes(pd,np):
        try:
            v=fn()
            if isinstance(v,np.generic):v=v.item()
        except Exception as e:v=type(e).__name__
        rows.append([issue,label,expected,v,bool(v==expected)])
    print(json.dumps(dict(version=pd.__version__,numpy=np.__version__,results=rows)))

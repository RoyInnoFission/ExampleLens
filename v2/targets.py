"""Explicit, finite registry of single-parameter alternatives. No source evaluation."""
from dataclasses import dataclass
import math, statistics
import numpy as np
import pandas as pd
import polars as pl
import scipy.stats as st
import scipy.special as sp
import scipy.ndimage as nd
import sklearn.preprocessing as prep
from sklearn.metrics import pairwise

@dataclass(frozen=True)
class Task:
    api: str
    option: str
    left: object
    right: object
    rule: str
    call: object
    @property
    def name(self):
        return self.api+":"+self.option

TASKS={}
def register(api,opt,a,b,rule,fn):
    t=Task(api,opt,a,b,rule,fn)
    if t.name in TASKS: raise ValueError(t.name)
    TASKS[t.name]=t

def axes(prefix, obj, names, fn, rule="axis"):
    for nm in names.split():
        f=getattr(obj,nm)
        register(prefix+'.'+nm,'axis',0,1,rule,
                 lambda x,v,f=f:fn(f,x,v))

axes("numpy",np,"sum prod mean median std var amin amax ptp all any argmin argmax nanmin nanmax nansum nanprod nanmean nanmedian nanstd nanvar nanargmin nanargmax count_nonzero",
     lambda f,x,v:f(x,axis=v))
axes("numpy",np,"sort argsort cumsum cumprod nancumsum nancumprod diff flip",
     lambda f,x,v:f(x,axis=v),"matrix")
axes("pandas.DataFrame",pd.DataFrame,"min max mean median sum prod std var nunique any all skew sem idxmin idxmax",
     lambda f,x,v:f(pd.DataFrame(x),axis=v))
axes("pandas.DataFrame",pd.DataFrame,"count",lambda f,x,v:f(pd.DataFrame(x),axis=v),"missing_axis")
axes("pandas.DataFrame",pd.DataFrame,"cumsum cumprod cummin cummax diff rank pct_change",
     lambda f,x,v:f(pd.DataFrame(x),axis=v),"matrix")
axes("scipy.stats",st,"iqr sem skew kurtosis gmean hmean variation entropy tmin tmax tmean tstd tvar median_abs_deviation circmean circstd circvar rankdata zscore",
     lambda f,x,v:f(x,axis=v))
axes("scipy.special",sp,"softmax log_softmax logsumexp",lambda f,x,v:f(x,axis=v),"matrix")
axes("sklearn.preprocessing",prep,"normalize scale minmax_scale maxabs_scale robust_scale",
     lambda f,x,v:f(x,axis=v),"matrix")
for name in "sum prod min max mean median std var sem skew kurt cumsum cumprod cummin cummax".split():
    register("pandas.Series."+name,"skipna",True,False,"missing",
             lambda x,v,n=name:getattr(pd.Series(x),n)(skipna=v))
for nm in "std var sem".split():
    register("pandas.Series."+nm,"ddof",1,0,"dispersion",lambda x,v,n=nm:getattr(pd.Series(x),n)(ddof=v))
for nm in "std var nanstd nanvar".split():
    register("numpy."+nm,"ddof",0,1,"dispersion",lambda x,v,n=nm:getattr(np,n)(x,ddof=v))
for nm in "quantile nanquantile percentile nanpercentile".split():
    register("numpy."+nm,"method","linear","lower","order",
             lambda x,v,n=nm:getattr(np,n)(x,25 if "percent" in n else .25,method=v))
for nm in "duplicated drop_duplicates".split():
    register("pandas.Series."+nm,"keep","first","last","ties",
             lambda x,v,n=nm:getattr(pd.Series(x),n)(keep=v).index.to_numpy() if n=="drop_duplicates"
             else pd.Series(x).duplicated(keep=v))
register("pandas.Series.rank","method","average","min","ties",lambda x,v:pd.Series(x).rank(method=v))
register("pandas.Series.sort_values","ascending",True,False,"order",lambda x,v:pd.Series(x).sort_values(ascending=v))
register("pandas.Series.nunique","dropna",True,False,"missing",lambda x,v:pd.Series(x).nunique(dropna=v))
register("pandas.Series.value_counts","normalize",False,True,"order",lambda x,v:pd.Series(x).value_counts(normalize=v))
register("pandas.Series.quantile","interpolation","linear","lower","order",lambda x,v:pd.Series(x).quantile(.25,interpolation=v))
for nm in "shift diff".split():
    register("pandas.Series."+nm,"periods",1,-1,"order",lambda x,v,n=nm:getattr(pd.Series(x),n)(periods=v))
for nm in "skew kurtosis".split():
    register("scipy.stats."+nm,"bias",True,False,"dispersion",lambda x,v,n=nm:getattr(st,n)(x,bias=v))
register("scipy.stats.rankdata","method","average","min","ties",lambda x,v:st.rankdata(x,method=v))
register("scipy.stats.zscore","ddof",0,1,"dispersion",lambda x,v:st.zscore(x,ddof=v))
for nm in "uniform_filter1d gaussian_filter1d minimum_filter1d maximum_filter1d median_filter".split():
    register("scipy.ndimage."+nm,"mode","reflect","wrap","boundary",
             lambda x,v,n=nm:getattr(nd,n)(x,1 if n=="gaussian_filter1d" else 3,mode=v))
register("sklearn.preprocessing.binarize","threshold",0.,1.,"threshold",lambda x,v:prep.binarize(x[None,:],threshold=v))
register("sklearn.preprocessing.scale","with_mean",True,False,"dispersion",lambda x,v:prep.scale(x,with_mean=v))
register("sklearn.preprocessing.normalize","norm","l2","l1","dispersion",lambda x,v:prep.normalize(x[None,:],norm=v))
register("sklearn.preprocessing.robust_scale","with_centering",True,False,"dispersion",lambda x,v:prep.robust_scale(x,with_centering=v))
register("sklearn.metrics.pairwise.euclidean_distances","squared",False,True,"dispersion",
         lambda x,v:pairwise.euclidean_distances(x[:,None],squared=v))
for nm in "std var".split():
    register("polars.Series."+nm,"ddof",1,0,"dispersion",lambda x,v,n=nm:getattr(pl.Series(x),n)(ddof=v))
for nm in "sort arg_sort".split():
    register("polars.Series."+nm,"descending",False,True,"order",lambda x,v,n=nm:getattr(pl.Series(x),n)(descending=v))
for nm in "cum_sum cum_min cum_max cum_prod".split():
    register("polars.Series."+nm,"reverse",False,True,"order",lambda x,v,n=nm:getattr(pl.Series(x),n)(reverse=v))
register("polars.Series.quantile","interpolation","linear","lower","order",lambda x,v:pl.Series(x).quantile(.25,interpolation=v))
register("polars.Series.rank","method","average","min","ties",lambda x,v:pl.Series(x).rank(method=v))
register("polars.Series.shift","n",1,-1,"order",lambda x,v:pl.Series(x).shift(n=v,fill_value=0))
register("polars.Series.diff","n",1,2,"order",lambda x,v:pl.Series(x).diff(n=v).fill_null(0))
register("python.sorted","reverse",False,True,"order",lambda x,v:sorted(x,reverse=v))
register("python.statistics.quantiles","method","exclusive","inclusive","order",
         lambda x,v:statistics.quantiles(x.tolist(),method=v))
register("python.round","ndigits",0,1,"decimal",lambda x,v:[round(float(a),v) for a in x])
register("python.math.isclose","abs_tol",0.,1.,"threshold",lambda x,v:[math.isclose(a,0,abs_tol=v) for a in x])
register("python.enumerate","start",0,1,"order",lambda x,v:[i for i,_ in enumerate(x,start=v)])

def evaluate(t,x,alternate=False):
    """Observe numeric positional values, using indices for drop_duplicates."""
    v=t.right if alternate else t.left
    with np.errstate(all="ignore"):
        return np.asarray(t.call(x.copy(),v),dtype=float)

def contrast(a,b):
    if a.shape!=b.shape: return "shape"
    eq=np.isclose(a,b,rtol=1e-7,atol=1e-10,equal_nan=True)
    if eq.all():return "same"
    return "finite" if ((~eq)&np.isfinite(a)&np.isfinite(b)).any() else "special"

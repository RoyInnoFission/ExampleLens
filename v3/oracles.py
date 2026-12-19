"""Expected answers in Python. Numeric nulls in inputs denote JavaScript NaN."""
from math import floor,ceil,fsum,isclose
from sys import float_info
M=float_info.max
# The two quantile selection bugs used different documented quantile conventions.
CASES={
'permute':('boundary','real',[1,2,3],'input preserved after Heap permutations'),
'overflow':('order','real',[-M,M],'sorted type 7 lower quartile'),
'weighted':('boundary','real',[1e16,1,-1e16],'mean under unit weights'),
'choose':('boundary','real',[1,2],'choose zero objects'),
'minimum':('missing','nan',[1,None,2],'minimum propagates NaN'),
'quantiles':('order','real',[31,16,67,56,16,12,79,13,3,37,41,68,3,52,88,55,44,7],'unordered quantiles under type 7'),
'quartiles':('order','real',[500,468,454,469],'historical sample quartiles'),
'rank':('missing','nan',[1,1,1,None,2,3,3,3],'original index of lower median, any valid tie accepted'),
'threshold':('boundary','real',[0,1,2,3],'explicit thresholds in the half-open interval (min,max]'),
'histogram':('boundary','real',[0,0,0,10,20,20],'iterable histogram retains every datum'),
'assoc':('order','real',[1,2],'set second item from end to 8'),
'drop':('boundary','real',[1,3,5],'zero-drop transducer preserves its input'),
'index':('missing','nan',[1,2,None,None],'first NaN from offset one'),
'unique':('ties','real',[8,10,10],'sorted objects unique by numeric key'),
'slice':('order','real',[1,2,3],'lazy filter truthy values then slice positions one and two')}
def valid(k,x):
    if k in ('overflow','unique'):return sorted(x)==x
    if k=='rank':return any(v is not None for v in x)
    return True
def expected(k,x):
    if k in ('permute','drop'):return x
    if k=='weighted':return fsum(x)/len(x)
    if k=='choose':return [[]]
    if k=='minimum':return 'NaN' if None in x else min(x)
    if k in ('quantiles','quartiles','overflow'):
        a=sorted(x)
        def q(p):
            if k=='quartiles':
                z=len(a)*p
                if z!=int(z):return a[ceil(z)-1]
                if len(a)%2==0:return (a[int(z)-1]+a[int(z)])/2
                return a[int(z)]
            z=(len(a)-1)*p
            w=z-floor(z)
            return fsum([(1-w)*a[floor(z)],w*a[ceil(z)]])
        if k=='overflow':return q(.25)
        return [q(p) for p in ([.75,0,.1,.95,.2] if k=='quantiles' else [.25,.5,.75])]
    if k=='rank':
        a=sorted(v for v in x if v!=None)
        return {'indices':[j for j,v in enumerate(x) if v==a[(len(a)-1)//2]]}
    if k=='threshold':return 1+sum(min(x)<v<=max(x) for v in range(4))
    if k=='histogram':return len(x)
    if k=='assoc':return x[:-2]+[8,x[-1]]
    if k=='index':return next((i for i,y in enumerate(x) if i>=1 and y==None),-1)
    if k=='unique':return list(dict.fromkeys(x))
    if k=='slice':return [v for v in x if v][1:3]
    raise KeyError(k)
def agrees(a,b):
    if isinstance(b,dict):return a in b['indices']
    if type(a) in (int,float) and type(b) in (int,float):return isclose(a,b,rel_tol=1e-7,abs_tol=1e-10)
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(agrees(x,y) for x,y in zip(a,b))
    return a==b
def classify(a,b,e):
    if 'limit' in (a[0],b[0]):return 'inconclusive'
    if b[0]!='ok' or not agrees(b[1],e):return 'fixed_fails'
    if a[0]=='exception':return 'exception'
    if not agrees(a[1],e):return 'value'
    return 'pass' if agrees(a[1],b[1]) else 'both_correct'

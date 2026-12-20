"""Integer-unit rounding. Independent quotient reference and two interchangeable engines."""
from common import *
import decimal,random
from fractions import Fraction
modes=['UP','DOWN','CEIL','FLOOR','HALF_UP','HALF_DOWN','HALF_EVEN','HALF_CEIL','HALF_FLOOR']
def reference(x,mode):
    c,s,k=x;den=10**(s-k);n,r=divmod(abs(c),den);sign=-1 if c<0 else 1
    up={'UP':True,'DOWN':False,'CEIL':c>0,'FLOOR':c<0}
    if mode.startswith('HALF_'):
        inc=2*r>den or (2*r==den and (n%2==1 if mode=='HALF_EVEN' else up[mode[5:]]))
    else:inc=up[mode]
    return str(sign*(n+int(bool(r) and inc)))
def dec(c,scale,mode):
    d=decimal.Decimal(c).scaleb(-scale)
    if mode=='HALF_CEIL':mode='HALF_UP' if c>=0 else 'HALF_DOWN'
    if mode=='HALF_FLOOR':mode='HALF_DOWN' if c>=0 else 'HALF_UP'
    key={'CEIL':'CEILING','FLOOR':'FLOOR'}.get(mode,mode)
    return int(d.to_integral_value(rounding=getattr(decimal,'ROUND_'+key)))
def frac(c,scale,mode):
    v=Fraction(c,10**scale);u=math.ceil(v);l=math.floor(v)
    if mode=='HALF_EVEN':return round(v)
    if mode.startswith('HALF_'):
        if u-v!=v-l:return round(v)
        mode=mode[5:]
    return {'DOWN':int(v),'UP':u if v>=0 else l,'FLOOR':l,'CEIL':u}[mode]
def engine(xs,func):
    def ops(x):
        c,s,k=x;a=s-k
        out={}
        for m in modes:
            z=func(c,a,m)
            out[m]=z
            out['abs.'+m]=abs(z)
            out['reverse.'+m]=-z
            out['integer.'+m]=func(c,s,m)*10**k
            out['double.'+m]=func(func(c,a-1,'HALF_UP'),1,m)
        return {k:str(v) for k,v in out.items()}
    records=[ops(x) for x in xs]
    return {k:tuple(r[k] for r in records) for k in records[0]}
def make():
    pool=[[1234,3,1],[109,2,1],[19,1,0],[201,2,0],[707,3,2],[-103,2,0],[-609,2,1],[-341,2,1],
          [145,2,1],[-125,2,1],[155,2,1],[-135,2,1],[10049,4,2],[-10049,4,2],[10051,4,2],[-10051,4,2]]
    points=set()
    for n in [0,1,2,9,10,53,100,101,125,199,267,999,1007,9999]:
        for k in (0,1,2,3):
            for sign in [-1,1]:
                for r in [0,1,49,50,51,99]:
                    points.add((sign*(n*100+r),k+2,k))
    for n in [5,15,25,35,45,55,65,75,85,95,1005,1015,1055,1075,1255,2005,2675,10075,35285]:
        for k in [0,1,2,3]:
            for sg in [-1,1]:points.add((sg*n,k+1,k))
    points-=set(map(tuple,pool))
    assert len(set(map(tuple,pool)))==16
    return dict(pool=pool,challenge=sorted(points,key=lambda x:sha(enc(x))))
def tie(x):
    c,s,k=x
    return abs(c)%(10**(s-k))*2==10**(s-k)

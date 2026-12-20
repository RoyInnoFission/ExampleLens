"""Two operator backends. Neither takes task names, reference answers or target code."""
from bank11 import *
from datetime import date,timedelta
from calendar import monthrange,isleap
def stamp(d):return d.year*10000+d.month*100+d.day
def calendar_ops(x,second=False):
    y,m,d,k=x
    if second:
        import pandas as pd
        z=pd.Timestamp(year=y,month=m,day=d)
        def shift(t):
            a,b=divmod(12*z.year+z.month-1+t,12)
            start=pd.Timestamp(year=a,month=b+1,day=1)
            return start.replace(day=min(z.day,start.days_in_month))
        leap=int(z.is_leap_year);length=z.days_in_month
    else:
        z=date(y,m,d)
        def shift(t):
            yy,mm=divmod(12*y+m-1+t,12)
            return z.replace(year=yy,month=mm+1,day=min(d,monthrange(yy,mm+1)[1]))
        leap=int(isleap(y));length=monthrange(y,m)[1]
    def iso_start(a):
        w=z.replace(year=a,month=1,day=4)
        return w-timedelta(days=w.weekday())
    iy,iw,idow=z.isocalendar()
    def weeks(a):return z.replace(year=a,month=12,day=28).isocalendar()[1]
    out=dict(leap=leap,length=length,daycount=365+leap,q=(m+2)//3,
           weekday=z.weekday(),sunday=(z.weekday()+1)%7,isoDay=idow,week=iw,iso=iy,
           weeks=weeks(y),isoweeks=weeks(iy),ordinal=(z-z.replace(month=1,day=1)).days+1)
    graph={'input':z,'replace-day':z.replace(day=1)+timedelta(days=k-1),
        'replace-month':shift(k%12+1-m),'month-start':z.replace(day=1),
        'month-end':z.replace(day=length),'year-start':z.replace(month=1,day=1),
        'year-end':z.replace(month=12,day=31),'quarter-start':z.replace(month=3*((m-1)//3)+1,day=1),
        'quarter-end':shift(3-(m-1)%3).replace(day=1)-timedelta(days=1),
        'iso-start':iso_start(iy),'iso-end':iso_start(iy+1)-timedelta(days=1)}
    for step in [1,3,12]:graph['months'+str(step)]=shift(k*step)
    for step in [1,7]:graph['days'+str(step)]=z+timedelta(days=k*step)
    for day in [0,6]:
        first=z-timedelta(days=(z.weekday()-day)%7)
        graph['week-start'+str(day)]=first
        graph['week-end'+str(day)]=first+timedelta(days=6)
    for n,t in graph.items():
        out[n]=stamp(t);out[n+'.year']=t.year;out[n+'.month']=t.month;out[n+'.day']=t.day
        out[n+'.delta']=(t-z).days
    return {n:norm(v) for n,v in out.items()}
def sequence_ops(x,second=False):
    import numpy as np
    z=np.array(x,dtype=float);n=len(x)
    result={'product':np.prod(z) if second else math.prod(x)}
    transforms={'raw':x,'abs':list(map(abs,x)),'square':[a*a for a in x],
       'shift':[a-x[0] for a in x],'diff':[a-b for a,b in zip(x[1:],x)]}
    for key,v in transforms.items():
        if second:
            w=np.asarray(v,dtype=float);middle=np.median(w)
            d=dict(min=w.min(),max=w.max(),sum=w.sum(),mean=w.mean(),median=middle,
                span=np.ptp(w),variance=np.var(w),sample=np.var(w,ddof=1),std=np.std(w),
                sstd=np.std(w,ddof=1),mad=np.median(np.abs(w-middle)),rms=np.sqrt(np.mean(w*w)))
        else:
            mid=statistics.median(v)
            d=dict(min=min(v),max=max(v),sum=sum(v),mean=statistics.mean(v),median=mid,
                span=max(v)-min(v),variance=statistics.pvariance(v),sample=statistics.variance(v),
                std=statistics.pstdev(v),sstd=statistics.stdev(v),mad=statistics.median(abs(a-mid) for a in v),
                rms=math.sqrt(statistics.mean([a*a for a in v])))
        result.update({key+'.'+k:a for k,a in d.items()})
    return {k:norm(v) for k,v in result.items()}
def columns(xs,kind,second):
    f=calendar_ops if kind=='date' else sequence_ops
    data=[f(x,second) for x in xs]
    return {k:tuple(r[k] for r in data) for k in sorted(data[0])}

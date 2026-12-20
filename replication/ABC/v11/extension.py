from common import *
from reference11 import dates
from bank11 import norm
def inputs():
    import random,calendar
    earlier=read('bank.json')['date'];seen=set(map(tuple,earlier['pool']+earlier['challenge']))
    g=random.Random(801119);a=[]
    for y in (4,12,36,64,92,97,98,99,100,101,390,400,1584,1800,1899,1900,1968,1988,1996,2000,2001,2008,2010,2015,2020,2022,2023,2024,2025,2028,2040,2096,2100,2200,2400):
        for m in [1,2,3,4,6,9,11,12]:
            d=calendar.monthrange(y,m)[1]
            for day in (1,d):
                k=g.choice([-2,-1,1,2,3,4,5])
                t=(y,m,day,k)
                if t not in seen and y+k>=2:a.append(t)
    a=sorted(set(a),key=lambda t:sha(enc(['new',t])))
    # A fixed mix of leap days, boundary dates and ordinary inputs.
    pool=[]
    for cond,num in [(lambda t:t[1:3]==(2,29),3),(lambda t:t[1:3]==(12,31),3),(lambda t:t[1:3]==(1,1),3),(lambda t:True,7)]:
        pool.extend([t for t in a if cond(t) and t not in pool][:num])
    return dict(pool=pool,challenge=[t for t in a if t not in pool][:320])
basic='year month day isoDay dayOfYear isoWeek isoYear daysInMonth leap parseISO addYears addMonths addDays'.split()
tasks=basic+[a+'.'+b for a in ['addYears','addMonths','addDays'] for b in ['year','month','day']]
def labels(xs):
    def f(x):
        z=dates(x)
        for name in tasks:
            if '.' not in name:continue
            n,b=name.split('.');raw=z[n]
            z[name]={'year':raw//10000,'month':raw//100%100,'day':raw%100}[b]
        return {n:norm(z[n]) for n in tasks}
    a=[f(x) for x in xs]
    return {n:[d[n] for d in a] for n in tasks}
if __name__=='__main__':
    if 'score' in sys.argv:
        verify('holdout-lock.json');save('transfer-key.json',labels(read('transfer-bank.json')['challenge']))
    else:
        b=inputs();save('transfer-bank.json',b);save('transfer-pool.json',labels(b['pool']))

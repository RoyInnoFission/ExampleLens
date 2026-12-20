"""Input-only experiment. No historical release or outcomes needed."""
from common import *
from datetime import date
def lengths(y,m):
    import calendar
    return calendar.monthrange(y,m)[1]
cal=[
(2000,2,29,1),(1900,2,28,3),(2019,1,31,1),(2023,3,31,-1),(2016,1,1,-3),(2014,12,30,2),
(2022,12,31,-4),(2011,1,2,12),(2017,4,30,-12),(2003,6,3,7),(2100,2,1,-5),(2020,2,29,-1),
(2033,11,4,0),(2015,12,31,1),(2018,12,31,5),(2021,1,3,-2)]
def datebank():
    out=[]
    for y in [8,42,96,99,100,400,1582,1600,1700,1800,1899,1900,1904,1969,1970,1999,2000,2004,2012,2015,2016,2018,2019,2020,2021,2024,2099,2100,2200,2399,2400]:
        for j,(m,d) in enumerate([(1,1),(1,3),(1,31),(2,28),(2,-1),(3,1),(3,31),(4,30),(8,31),(11,30),(12,28),(12,29),(12,30),(12,31)]):
            k=[1,-1,2,-3,4,-2,0,3,5,-5,1,2,-1,1][j]
            out.append((y,m,lengths(y,m) if d<0 else d,k))
    out=[x for x in dict.fromkeys(out) if x not in cal and x[0]+x[3]>=1]
    return dict(pool=cal,challenge=sorted(out,key=lambda x:sha(enc(x))))
def statsbank():
    import random
    g=random.Random(51629)
    pool=[tuple(g.randrange(-40,41) for i in range(5)) for j in range(14)]
    pool.extend([(0,0,0,0,0),(2,2,-1,2,10)])
    xs=[]
    for i in range(32):
        a=g.randint(1,50);b=g.randint(1,20)
        xs.extend([(a,a,a,a,a),(a,b,a,-a,0),(a,a,b,b,-1),(a,0,0,0,b),
                   (1000000000+a,1000000000,1000000000+b,1000000000-1,1000000000-a),
                   (10**16,a,-10**16,b,1),(-10**16,10**16,a,b,1),(a,10**16,b,-10**16,0)])
    xs.extend([tuple(g.randrange(-90,90) for _ in range(5)) for _ in range(40)])
    return dict(pool=pool,challenge=sorted(set(xs)-set(pool),key=lambda x:sha(enc(x))))
ops={'date':'year month day weekday isoDay dayOfYear isoWeek isoYear isoWeeks weeksOfIsoYear daysInMonth daysInYear leap quarter addMonths addYears addQuarters addDays addWeeks startMonth endMonth startYear endYear startQuarter endQuarter startIso endIso startIsoYear endIsoYear setMonth setYear setDate parseISO'.split(),
     'stats':'sum mean median min max range product variance sampleVariance stdev sampleStdev mad rms'.split()}
def norm(z):
    if z is None or not math.isfinite(float(z)):return None
    if isinstance(z,int) and abs(z)<10**10:return str(z)
    if z==0:return '0'
    if abs(z)<1e10 and float(z).is_integer():return str(int(z))
    return format(float(z),'.10g')
if __name__=='__main__':save('bank.json',{'date':datebank(),'stats':statsbank()})

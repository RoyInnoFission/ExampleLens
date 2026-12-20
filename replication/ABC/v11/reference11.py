"""Arithmetic specification. Keep challenge answers outside the prediction process."""
from bank11 import *
from fractions import Fraction as F
def leap(y):return int(y%4==0 and (y%100!=0 or y%400==0))
def size(y,m):return [31,28+leap(y),31,30,31,30,31,31,30,31,30,31][m-1]
def jan(y):
    t=y-1
    return 365*t+t//4-t//100+t//400
def iso(y):return jan(y)+3-(jan(y)+3)%7
def stamp(y,m,d):return (y*100+m)*100+d
def ordinal(y,i):
    while i<jan(y):y-=1
    while i>=jan(y+1):y+=1
    i-=jan(y);m=1
    while i>=size(y,m):i-=size(y,m);m+=1
    return stamp(y,m,i+1)
def dates(x):
    y,m,d,k=x;start=jan(y)+sum(size(y,j) for j in range(1,m));n=start+d-1
    iy=y-(n<iso(y))+(n>=iso(y+1));q=(m-1)//3
    def shift(a):
        yy,mm=divmod(y*12+m-1+a,12);mm+=1
        return stamp(yy,mm,min(d,size(yy,mm)))
    return dict(year=y,month=m,day=d,weekday=(n+1)%7,isoDay=n%7+1,dayOfYear=n-jan(y)+1,
        isoWeek=(n-iso(iy))//7+1,isoYear=iy,isoWeeks=(iso(y+1)-iso(y))//7,weeksOfIsoYear=(iso(iy+1)-iso(iy))//7,
        daysInMonth=size(y,m),daysInYear=365+leap(y),leap=leap(y),quarter=q+1,
        addMonths=shift(k),addYears=shift(12*k),addQuarters=shift(3*k),addDays=ordinal(y,n+k),addWeeks=ordinal(y,n+7*k),
        startMonth=stamp(y,m,1),endMonth=stamp(y,m,size(y,m)),startYear=stamp(y,1,1),endYear=stamp(y,12,31),
        startQuarter=stamp(y,3*q+1,1),endQuarter=stamp(y,3*q+3,size(y,3*q+3)),startIso=ordinal(y,n-n%7),endIso=ordinal(y,n-n%7+6),
        startIsoYear=ordinal(y,iso(iy)),endIsoYear=ordinal(y,iso(iy+1)-1),setMonth=shift(k%12+1-m),setYear=shift(12*k),
        setDate=ordinal(y,start+k-1),parseISO=stamp(y,m,d))
def stats(x):
    a,b,c,d,e=sorted(x);m=F(sum(x),len(x));ss=sum((z-m)**2 for z in x)
    return dict(sum=sum(x),mean=m,median=c,min=a,max=e,range=e-a,product=math.prod(x),variance=ss/5,sampleVariance=ss/4,
        stdev=math.sqrt(ss/5),sampleStdev=math.sqrt(ss/4),mad=sorted(abs(z-c) for z in x)[2],rms=math.sqrt(F(sum(z*z for z in x),5)))
def evaluate(name):
    b=read('bank.json');out={}
    for kind,ls in ops.items():
        values=[(dates if kind=='date' else stats)(x) for x in b[kind][name]]
        for op in ls:out[op]=[norm(z[op]) for z in values]
    return out
if __name__=='__main__':
    part=sys.argv[1];assert part in ('pool','challenge')
    if part=='challenge':verify('forecast-lock.json')
    save(part+'.json',evaluate(part))

"""Conservative simple-ring checks. Use fixed integer grids for all accepted coordinates."""
from base12 import *
import math
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def edges(r):return zip(r,r[1:]+r[:1])
def area(r):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in edges(r)))
def intersects(a,b,c,d):
    if any(max(a[i],b[i])<min(c[i],d[i]) or max(c[i],d[i])<min(a[i],b[i]) for i in (0,1)):return False
    return cross(a,b,c)*cross(a,b,d)<=0 and cross(c,d,a)*cross(c,d,b)<=0
def inside(p,r):
    return sum((a[1]>p[1])!=(b[1]>p[1]) and (cross(a,b,p)>0)==(b[1]>a[1]) for a,b in edges(r))%2==1
def valid(poly):
    if not poly or sum(map(len,poly))>450:return False
    seg=[]
    for j,r in enumerate(poly):
        if len(r)<3 or not area(r) or len(set(map(tuple,r)))!=len(r):return False
        if any(len(p)!=2 or any(type(c)!=int or abs(c)>10**6 for c in p) for p in r):return False
        for i,(a,b) in enumerate(edges(r)):
            c=r[i-1]
            if cross(c,a,b)==0 and sum((c[k]-a[k])*(b[k]-a[k]) for k in (0,1))>0:return False
            for t,u,h,l in seg:
                if j==h and (l+1==i or (l==0 and i==len(r)-1)):continue
                if intersects(a,b,t,u):return False
            seg.append((a,b,j,i))
        if j and (not inside(r[0],poly[0]) or any(inside(r[0],q) or inside(q[0],r) for q in poly[1:j])):return False
    return True
def square(a,b,n):return [[a,b],[a+n,b],[a+n,b+n],[a,b+n]]
def corpus():
    raw=read('fixtures.gz');out=[];review=[]
    for n,p in raw.items():
        rings=[]
        for r in p:
            pts=[]
            for z in r:
                pt=[int(u) if isinstance(u,float) and u.is_integer() else u for u in z]
                if not pts or pts[-1]!=pt:pts.append(pt)
            if len(pts)>1 and pts[0]==pts[-1]:pts.pop()
            rings.append(pts)
        ok=valid(rings)
        review.append(dict(name=n,accepted=int(ok)))
        if ok:
            for k,q in enumerate([rings,[r[::-1] for r in rings],[[[-y,x] for x,y in r] for r in rings]]):
                out.append([n+':'+str(k),q])
    tab('fixture-flow.csv',review)
    for k in range(1,7):
        for skew in (0,1,2):
            rings=[square(0,0,12*k+18)]+[square(4+12*i,4+12*j+(i%2)*skew,6) for i in range(k) for j in range(k)]
            for reverse in (0,1):
                q=[rings[0]]+rings[1:][::(-1 if reverse else 1)]
                assert valid(q);out.append(['grid',q])
    for k in (4,8,9,12,16,20,24,28,32,40,60,72,90):
        r=[[0,0],[4*k,0],[4*k,10]]
        for j in reversed(range(k)):r.extend([[4*j+3,10],[4*j+3,2],[4*j+1,2],[4*j+1,10]])
        r.append([0,10]);assert valid([r])
        out.extend([['comb',[r]],['comb',[r[::-1]]]])
    return out
def projection(q):
    a=area(q[0]);b=sum(area(r) for r in q[1:])
    return list(map(str,[a-b,a+b,a,b,a-b+1,2*(a-b),len(q[0])]))
def check_mesh(q,res):
    pts=sum(q,[])
    if type(res)!=list or len(res)%3 or any(type(i)!=int or not 0<=i<len(pts) for i in res):return 'invalid'
    return str(sum(abs(cross(pts[a],pts[b],pts[c])) for a,b,c in zip(*[iter(res)]*3)))

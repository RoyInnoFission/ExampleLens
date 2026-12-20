"""A small independent JSON Patch interpreter for the bounded edit study."""
from base12 import *
from copy import deepcopy
import re
sys.path.insert(0,str(H.parent/'v11'))
from protected import maximize,vectors
from oracle11 import decode
from lens11 import schedule

def path(p):
    if p=='':return []
    if not isinstance(p,str) or not p.startswith('/') or re.search(r'~(?![01])',p):raise ValueError('pointer')
    return [s.replace('~1','/').replace('~0','~') for s in p[1:].split('/')]
def index(doc,key,add=False):
    if isinstance(doc,dict):
        if not add and key not in doc:raise KeyError(key)
        return key
    if not isinstance(doc,list):raise ValueError('container')
    if add and key=='-':return len(doc)
    if not re.fullmatch('0|[1-9][0-9]*',key):raise ValueError('position')
    j=int(key)
    if j>=len(doc)+int(add):raise IndexError(j)
    return j
def lookup(doc,keys):
    for k in keys:doc=doc[index(doc,k)]
    return doc
def run(doc,ops):
    doc=deepcopy(doc)
    if type(ops)!=list:raise ValueError('patch')
    for z in ops:
        p=path(z['path']);op=z['op']
        if op=='test':
            if enc(lookup(doc,p))!=enc(z['value']):raise ValueError('failed test')
            continue
        if op in ['copy','move']:
            q=path(z['from']);val=deepcopy(lookup(doc,q))
            if op=='move':
                if q==p:continue
                if p[:len(q)]==q:raise ValueError('own child')
                a=lookup(doc,q[:-1]);a.pop(index(a,q[-1]))
            op='add'
        elif op in ['add','replace']:val=deepcopy(z['value'])
        elif op!='remove':raise ValueError(op)
        if not p:
            if op=='remove':raise ValueError('root removal')
            doc=val;continue
        parent=lookup(doc,p[:-1]);j=index(parent,p[-1],op=='add')
        if op=='remove':parent.pop(j)
        elif op=='add' and type(parent)==list:parent.insert(j,val)
        else:parent[j]=val
    return doc
def pairs():
    vals=[None,0,False,True,1,-3,'','blue','café',[],[1,1],{'id':1}]
    d=[{},*[{k:v} for k in ('name','bin/row','approx~cost','2024') for v in vals]]
    d+=[{'items':[{'id':k,'qty':v},'tea'],'available':True} for k,v in enumerate(vals)]
    l=[[],[0,1],[1,0],[False,True],[True,False],[1,1,2],[2,1,1],[0],[False],[1],[True],[[],{}],[{},[]]]
    l+=[[v,'red',0,v] for v in vals]+[[dict(id=2),dict(id=1),v] for v in vals]
    out=[]
    for group in [d,l]:
        s=sorted(([a,b] for a,b in itertools.product(group,repeat=2) if enc(a)!=enc(b)),key=lambda z:digest(enc(z)))
        out+=s[:650]
    return out
def signatures(x):
    a,b=x
    def erase(t):
        if type(t)==bool:return int(t)
        if type(t)==list:return [erase(v) for v in t]
        if type(t)==dict:return {k:erase(v) for k,v in t.items()}
        return t
    merge={**a,**b} if type(b)==dict else a+b
    return [enc(v).decode() for v in [b,a,merge,erase(b),list(b),{},{'items':b},[b]]]
def design():
    pool=[[{'old':j},{'ready':bool(j%2),'count':j+1}] for j in range(16)]
    xs=pairs()
    assert len(set(map(enc,pool+xs)))==16+len(xs)
    s=[signatures(x) for x in pool+xs];views=[dict(enumerate(zip(*s)))];opt=maximize(views)
    y=[z[0] for z in s[:16]]
    a=list(schedule([[i] for i in range(16)],y.__getitem__,vectors(views)))
    pred={}
    for method,ix in dict(exact=opt['indices'],first=list(range(8)),pair=opt['pair_indices'],adaptive=a).items():
        pred[method]=decode(views,{i:y[i] for i in ix})[0]
    save('records.gz',dict(pool=pool,xs=xs,pred=pred,plan=opt))
    lock('record-lock.json',['method-lock.json','records.py','records_fetch.py','records.gz','followup.md'])
    print(len(xs),opt)
if __name__=='__main__':design()

"""ExampleLens command-line tool using exact robust coverage for selecting eight labels."""
from protected import maximize,vectors,consensus
from operators11 import columns,norm
from rounding import engine,dec,frac
import sys,json
from datetime import date
def candidates(domain,pool,tests):
    xs=[tuple(x) for x in [*pool,*tests]]
    if len(pool)!=16 or not 1<=len(tests)<=1024:raise ValueError('Use 16 examples and 1 to 1024 tests')
    if len(set(xs))!=len(xs):raise ValueError('Repeated inputs')
    width={'date':4,'stats':5,'round':3}[domain]
    for x in xs:
        if len(x)!=width or any(type(n)!=int or abs(n)>10**16 for n in x):raise ValueError('Input must be a bounded integer tuple')
        if domain=='date':
            y,m,d,k=x
            date(y,m,d)
            if not (2<=y<=9998 and 2<=y+k<=9998 and abs(k)<=120):raise ValueError('Date shift outside bounds')
        elif domain=='round':
            c,s,k=x
            if not (0<=k<s<=12):raise ValueError('Use 0 <= digits < scale <= 12')
    if domain=='round':return [engine(xs,f) for f in [dec,frac]]
    return [columns(xs,domain,j) for j in (0,1)]
def decode(views,known):
    if len(known)!=8 or not set(known)<=set(range(16)):raise ValueError('Eight distinct example answers required')
    labels=vectors(views)
    radius=[p for p in labels if sum(p[i]!=v for i,v in known.items())<=1]
    return [consensus(radius,j) for j in range(16,len(labels[0]))],len(radius)
def propose(domain,pool,tests,ask):
    views=candidates(domain,pool,tests);info=maximize(views)
    def value(i):
        v=ask(i)
        if domain=='stats':
            z=norm(float(v))
            if z is None:raise ValueError('Expected finite label')
            return z
        if type(v)==int or (type(v)==str and v.lstrip('-').isdigit()):return str(int(v))
        raise ValueError('Date and decimal labels must be integers')
    known={i:value(i) for i in info['indices']}
    out,count=decode(views,known)
    return dict(queried=list(known),survivors=count,protected_cells=info['guaranteed'],possible_cells=info['possible'],
                results=[dict(input=x,expected=z) for x,z in zip(tests,out)],
                condition='Requires a represented specification and at most one incorrect queried label. Null means abstain.')
if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8-sig') as f:data=json.load(f)
    examples=data['examples']
    print(json.dumps(propose(data['domain'],[x['input'] for x in examples],data['candidates'],lambda i:examples[i]['answer']),indent=2))

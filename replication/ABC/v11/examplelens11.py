"""Standalone selective oracle. It requires no benchmark labels or target versions."""
from lens11 import infer,order,schedule
from operators11 import columns,norm
def propose(kind,pool,candidates,ask):
    if kind not in ('date','stats'):raise ValueError('date or stats required')
    if not 8<=len(pool)<=32 or not 1<=len(candidates)<=512:raise ValueError('8 to 32 examples and 1 to 512 candidates')
    xs=list(map(tuple,[*pool,*candidates]))
    if len(set(xs))!=len(xs):raise ValueError('Use distinct inputs')
    if not all(len(x)==(4 if kind=='date' else 5) and all(type(z)==int and abs(z)<=10**16 for z in x) for x in xs):raise ValueError('Input format')
    if kind=='date':
        from datetime import date
        for y,m,d,k in xs:
            date(y,m,d)
            if abs(k)>120 or not 2<=y<=9998 or not 2<=y+k<=9998:raise ValueError('date shift outside tool bounds')
    views=[columns(xs,kind,t) for t in (0,1)]
    signatures=list(dict.fromkeys(v for table in views for v in table.values()))
    def request(i):
        x=norm(float(ask(i)))
        if x is None:raise ValueError('Expected a finite example answer')
        return x
    known=schedule(pool,request,signatures)
    test=list(range(len(pool),len(xs)))
    fore=infer(views,known,test)['el11']
    keys=order(xs,test,known,views,fore)
    return dict(queries=list(known),ranked=[dict(input=candidates[i],prediction=fore[i]) for i in keys])
def main():
    import json,sys
    with open(sys.argv[1],encoding='utf-8-sig') as f:payload=json.load(f)
    examples=payload['examples']
    result=propose(payload['domain'],[x['input'] for x in examples],payload['candidates'],lambda i:examples[i]['answer'])
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

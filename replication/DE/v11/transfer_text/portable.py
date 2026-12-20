"""Select calibration inputs for any domain with a supplied candidate-output table.
All values are non-empty canonical strings. No execution of supplied code.
"""
from core import *
from protected import maximize
from oracle11 import decode
def portable(data,ask=None):
    P=data['pool'];T=data['tests'];h=data['rules']
    if len(P)!=16 or not (1<=len(T)<=2048) or not (1<=len(h)<=48):
        raise ValueError('Expected 16 calibration inputs, 1–2048 tests, 1–48 candidate rules')
    if len({enc(z) for z in P+T})!=len(P)+len(T):raise ValueError('Duplicate or overlapping inputs')
    if any(len(row)!=len(P)+len(T) or any(type(x)!=str or not x for x in row) for row in h.values()):
        raise ValueError('One canonical string per input required')
    views=[{k:tuple(v) for k,v in h.items()}]
    opt=maximize(views);ix=opt['indices']
    out=dict(ask=[dict(index=i,input=P[i]) for i in ix],protected=opt['guaranteed'],total=opt['possible'])
    if ask is None and 'answers' not in data:return out
    y={i:ask(i) if ask else data['answers'][str(i)] for i in ix}
    if any(type(z)!=str or not z for z in y.values()):raise ValueError('Canonical string answers required')
    pred,n=decode(views,y)
    valid=data.get('compatible',[True]*len(T))
    if len(valid)!=len(T) or any(type(z)!=bool for z in valid):raise ValueError('One Boolean compatibility flag per test')
    out.update(survivors=n,results=[dict(input=t,expected=p if v else None,reason='incompatible' if not v else 'no survivor' if not n else 'disagreement' if p==None else 'consensus') for t,p,v in zip(T,pred,valid)])
    return out
if __name__=='__main__':
    print(json.dumps(portable(json.loads(Path(sys.argv[1]).read_bytes())),indent=2))

"""Audit the full finite edit space via a second enumeration; replay the live planner."""
import json,itertools,warnings
from collections import Counter
from pathlib import Path
import numpy as np
from study import sample,lock,OUT
from targets import TASKS, evaluate
from search import make_input,amplify
warnings.simplefilter('ignore')

def verify():
    assert lock()==json.loads((OUT/'lock.json').read_text())
    total=Counter()
    for case,r in zip(sample(),map(json.loads,(OUT/'trials.jsonl').read_text().splitlines()),strict=True):
        assert all(r[k]==v for k,v in case.items())
        t=TASKS[r['target']]
        x=make_input(t,r['vector'])
        kind,y,count,cost=amplify(t,x,4)
        total['inputs']+=1
        if r['base']!='same':
            assert kind==r['base'] and count==0
            continue
        assert [count,cost]==r['hits']['lens'][0] if cost else r['hits']['lens'][0]==[None,None]
        scale=max(map(abs,r['vector']))+2
        positions=[(0,1),(1,0)] if x.ndim==2 else [0,1]
        choices=[]
        for pos in positions:
            vals=list(dict.fromkeys([float(x[pos]),0.,scale,-scale,np.nan,float(x.flat[-1]),.25]))
            choices.append(vals)
        best=None
        for a,b in itertools.product(*choices):
            z=x.copy()
            z[positions[0]],z[positions[1]]=a,b
            c=int(np.sum(z!=x))
            if not c:continue
            total['candidates']+=1
            try:
                u,v=evaluate(t,z),evaluate(t,z,True)
            except (ValueError,TypeError,OverflowError,FloatingPointError,IndexError,ZeroDivisionError):
                total['invalid']+=1
                continue
            if u.size and v.size and (u.shape!=v.shape or not np.allclose(u,v,atol=1e-10,rtol=1e-7,equal_nan=True)):
                best=c if best is None else min(c,best)
                total['contrasts']+=1
        assert best==r['minimum'],r['id']
        total['certificates']+=1
    (OUT/'verification.json').write_text(json.dumps(total,indent=2))
    print(total)
if __name__=='__main__':verify()

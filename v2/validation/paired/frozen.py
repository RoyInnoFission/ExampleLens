import json,hashlib,sys,math
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
import search as s
import numpy as np
SEEDS=[[1,2,3,4],[2,2,2,2],[0,1,0,1]]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
    files=[ROOT/'search.py',ROOT/'targets.py',HERE/'protocol.md',HERE/'frozen.py']
    return {p.relative_to(ROOT).as_posix():sha(p) for p in files}
def prepare(seed,rule,kind):
    x=np.asarray(seed,float)
    pairs,letters=s.domain(x)
    if kind=='int':pairs=[p for p in pairs if all(i==None or letters[i].is_integer() for i in p)]
    elif kind=='real':pairs=[p for p in pairs if 3 not in p]
    else:assert kind=='nan'
    def cast(y):return [int(a) if kind=='int' else float(a) if math.isfinite(a) else None for a in y]
    t=SimpleNamespace(rule=rule,option='input')
    orders={'lens':s.plan(t,x,pairs),'cartesian':list(range(len(pairs))),'generic':s.plan(t,x,pairs,False)}
    for a in range(7219,7249):orders[str(a)]=dict(s.baselines(pairs,a))['random']
    return [cast(x)]+[cast(s.edit(x,p,letters)) for p in pairs],orders,[s.cost(p) for p in pairs]
if __name__=='__main__':
    with (HERE/'freeze.json').open('x') as f:json.dump(verify(),f,indent=2)
    print(sha(HERE/'freeze.json'))

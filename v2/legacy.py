"""Exploratory adapter for the old shared-matrix benchmark, separate from v2."""
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from targets import TASKS,contrast,evaluate
from search import plan
OUT=Path("results")

def run():
    old=json.loads((OUT/'legacy_summary.json').read_text())
    data=json.loads((OUT/'legacy_inputs.json').read_text())
    assert old['protocol']==data['protocol_sha256']
    names='min max sum prod mean median std var count nunique any all'.split()
    result={}
    for group,g in old["groups"].items():
        counts=[0]*4
        for r in data["rows"]:
            if r["dataset"]!=group:continue
            v=r["input"]
            m=np.zeros((len(v),len(v)),float)
            m[0]=v
            s=int(max(map(abs,v)))+2
            # Same alphabet, first row, four shared attempts and mandatory NaN.
            # Use the general axis priority over two added cells of a zero fill.
            pairs=[(1,None),(None,1),(2,None),(None,2)]
            order=plan(SimpleNamespace(option='axis',api='shared',rule='axis'),m,pairs)
            hit=set()
            for j,i in enumerate(order):
                x=m.copy()
                for col,letter in enumerate(pairs[i]):
                    if letter is not None:x[1,col]=[0,s,-s][letter]
                if j==3:x[-1,0]=np.nan
                for name in names:
                    t=TASKS["pandas.DataFrame."+name+":axis"]
                    if contrast(evaluate(t,x),evaluate(t,x,True))=="finite":hit.add(name)
                counts[j]+=len(hit)
        result[group]={k:a["curve"] for k,a in g["arms"].items()}
        result[group]["v2_shared_adapter"]=counts
    (OUT/'legacy.json').write_text(json.dumps(result,indent=2))
    print(result)
if __name__=="__main__":run()

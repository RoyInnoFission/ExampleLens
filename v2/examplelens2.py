"""Inspect two settings of one numeric API. Regression expectations require review."""
import argparse,json,warnings
import numpy as np
from targets import TASKS,evaluate
from search import make_input,amplify
from study import encode

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("target",nargs="?")
    p.add_argument("values",nargs="*",type=float)
    p.add_argument("--limit",type=int)
    p.add_argument("--list",action="store_true")
    args=p.parse_args()
    if args.list:
        for name,t in TASKS.items():print(name,t.left,t.right)
        return
    if args.target not in TASKS:p.error("Select a target from --list")
    if not 3<=len(args.values)<=8 or not all(abs(x)<=1000 for x in args.values):p.error("Supply 3 to 8 finite values in [-1000,1000]")
    if args.limit is not None and args.limit<0:p.error("Use a nonnegative limit")
    t=TASKS[args.target]
    x=make_input(t,args.values)
    kind,y,n,cost=amplify(t,x,args.limit)
    out=dict(target=t.name,settings=[t.left,t.right],input=encode(x),status=kind,edited_cells=cost,queries_after_seed=n)
    if y is not None and kind!='invalid':
        out.update(test=encode(y),designated=encode(evaluate(t,y)),alternative=encode(evaluate(t,y,True)))
    print(json.dumps(out,indent=2,allow_nan=False))

if __name__=="__main__":main()

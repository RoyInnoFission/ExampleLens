"""Plan or use generated rounding examples. Takes no target releases or test answers."""
import sys,json
from oracle11 import candidates
from synth11 import grid,synthesize
from rounding import engine,frac
def run(data):
    tests=list(map(tuple,data['candidates']))
    if len(set(tests))!=len(tests) or not 1<=len(tests)<=1024:raise ValueError('Use 1-1024 distinct inputs')
    for x in tests:
        if len(x)!=3 or not all(type(t)==int for t in x) or abs(x[0])>10**16 or not 0<=x[2]<x[1]<=12:
            raise ValueError('Invalid coefficient, scale or requested places')
    k=data.get('budget',12)
    if type(k)!=int or not 3<=k<=18:raise ValueError('Use a budget of 3-18')
    plan=synthesize([x for x in grid() if x not in set(tests)],tests,k)
    asked=plan['chosen']
    if 'examples' not in data:
        return dict(candidates=tests,budget=k,examples=[dict(input=x,answer=None) for x in asked])
    if [x['input'] for x in data['examples']]!=asked:raise ValueError('Run the planner first and keep example order')
    y=[x['answer'] for x in data['examples']]
    if any(type(a)!=int for a in y):raise ValueError('Provide integer answers in units of the last place')
    vs=engine(asked+tests,frac)
    eligible=[v for v in vs.values() if sum(v[i]!=str(a) for i,a in enumerate(y))<=1]
    def value(i):
        z={q[i] for q in eligible}
        return int(z.pop()) if len(z)==1 else None
    return dict(surviving_rules=len(eligible),results=[dict(input=x,expected=value(k+i)) for i,x in enumerate(tests)],
        condition='Requires a represented rounding rule and at most one bad example. Null means abstain.')
if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8-sig') as f:print(json.dumps(run(json.load(f)),indent=2))

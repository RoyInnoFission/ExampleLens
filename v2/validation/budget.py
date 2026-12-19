"""Replay the first four emitted calls per wrapper with a shared differential oracle.
This measures input choice among final tests. It cannot equalize generation costs.
"""
from panel import ROOT,OUT,MUTANTS,mutation
import subjects,inspect,importlib.util,json,collections
from unittest.mock import patch
from contextlib import ExitStack

def trace(f,stable):
    log=collections.defaultdict(list)
    def record(name,fn):
        def call(*a,**kw):
            args=inspect.signature(fn).bind(*a,**kw).args
            assert all(isinstance(x,inspect.signature(fn).parameters[n].annotation) for x,n in zip(args,inspect.signature(fn).parameters)),args
            log[name].append(args)
            return fn(*args)
        return call
    spec=importlib.util.spec_from_file_location('suite',f)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with ExitStack() as stack:
        for name in sorted(set(m[1] for m in MUTANTS)):
            stack.enter_context(patch.object(subjects,name,record(name,getattr(subjects,name))))
        for k,fn in vars(module).items():
            if k.startswith('test_') and k in stable:fn()
    return dict(log)

def main():
    evidence=json.loads((OUT/'generated.json').read_text())
    panels={}
    for s in range(7219,7224):
        prefix=f'typed/{s}/test_subjects.py'
        stable={k.split('::')[-1] for k,v in evidence['runs']['-1'].items() if k.startswith(prefix) and v=='passed'}
        log=trace(ROOT/prefix,stable)
        trials=[]
        for i,(_,f,_,_) in enumerate(MUTANTS):
            fn=getattr(subjects,f)
            args=log.get(f,[])[:4]
            base=[fn(*a) for a in args]
            with mutation(i):alt=[fn(*a) for a in args]
            hit=next((j for j,(a,b) in enumerate(zip(base,alt),1) if a!=b),None)
            trials.append(dict(id=i,base=base,alt=alt,hit=hit))
        panels[s]=dict(calls=log,trials=trials)
        print(s,len(log),sum(r['hit']!=None for r in trials))
    (OUT/'budget.json').write_text(json.dumps(panels,indent=1))
if __name__=='__main__':main()

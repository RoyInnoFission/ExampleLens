"""Small executable mutation comparison against self-contained pandas 2.2.3 tests.
A single temporary default substitution per process-local Series method, restored on exit.
"""
import ast, importlib, inspect, json, warnings
from pathlib import Path
from unittest.mock import patch
import pandas as pd
import pytest
import numpy as np
from targets import TASKS,evaluate

def cases(module):
    root=ast.parse(inspect.getsource(module))
    for cls in [root]+[n for n in root.body if isinstance(n,ast.ClassDef) and n.name.startswith('Test') and not n.decorator_list]:
        for n in cls.body:
            if (isinstance(n,ast.FunctionDef) and n.name.startswith('test_')
                    and not n.decorator_list and len(n.args.args)==int(cls!=root)):
                def call(c=cls,k=n.name):
                    parent=module if c is root else getattr(module,c.name)()
                    getattr(parent,k)()
                yield ('' if cls is root else cls.name+'.')+n.name,call

def status(call):
    try:call();return "pass"
    except pytest.skip.Exception:return 'skip'
    except Exception as e:return type(e).__name__

def main():
    warnings.simplefilter("ignore")
    assert pd.__version__=="2.2.3"
    rows=list(map(json.loads,Path('results/trials.jsonl').read_text().splitlines()))
    data=[]
    for fn in ('diff','drop_duplicates','nunique','quantile','rank','sort_values','value_counts','duplicated'):
        t=next(t for t in TASKS.values() if t.api=='pandas.Series.'+fn)
        mod=importlib.import_module('pandas.tests.series.methods.test_'+fn)
        tests=dict(cases(mod))
        raw=getattr(pd.Series,fn)
        sig=inspect.signature(raw)
        assert sig.parameters[t.option].default==t.left
        def changed(self,*args,**kw):
            bound=sig.bind(self,*args,**kw)
            if t.option not in bound.arguments:
                bound.arguments[t.option]=t.right
                calls.append(1)
            return raw(*bound.args,**bound.kwargs)
        dev=[]
        for name,test in tests.items():
            a=status(test)
            b=status(test)
            if a!="pass" or b!="pass":
                dev.append([name,a,b,None,0]);continue
            calls=[]
            with patch.object(pd.Series,fn,changed): after=status(test)
            dev.append([name,a,b,after,len(calls)])
        generated=[]
        for r in rows:
            if r['target']!=t.name or not r.get('witness'):continue
            # Test the actual library default, omitting the parameter.
            x=pd.Series(np.array(r['witness'],float))
            def assertion():
                result=getattr(x,fn)(.25) if fn=='quantile' else getattr(x,fn)()
                actual=np.asarray(result.index if fn=='drop_duplicates' else result,float)
                expected=np.array(r['expected'],float)
                assert actual.shape==expected.shape and np.allclose(expected,actual,rtol=1e-7,atol=1e-10,equal_nan=True)
            assertion()
            calls=[]
            with patch.object(pd.Series,fn,changed):s=status(assertion)
            generated.append([r['id'],s,len(calls)])
        summary=dict(target=t.name,eligible=sum(d[3] is not None for d in dev),
                     reached=sum(d[4]>0 for d in dev),failures=sum(d[4]>0 and d[3] not in ('pass','skip') for d in dev),
                     witnesses=len(generated),detected=sum(g[1]=='AssertionError' and g[2]>0 for g in generated))
        print(summary)
        data.append(dict(**summary,developer=dev,generated=generated))
    Path("results/developer.json").write_text(json.dumps(data,indent=2))

if __name__=='__main__':main()

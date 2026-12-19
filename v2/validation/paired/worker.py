"""One local, hash-checked project revision per isolated Python process."""
import sys,json,hashlib,importlib.util,contextlib,io
from pathlib import Path
H=Path(__file__).resolve().parent
def load(k,role):
    c=json.loads((H/'sources.json').read_text())[k]
    p=H/'.sources'/k/role
    hashes={f.relative_to(p).as_posix():hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*.py')}
    assert hashes==c[role+'_files']
    if c['repo']=='dgilland/pydash':
        sys.path.insert(0,str(p/'src'))
        import pydash as m
        assert Path(m.__file__).resolve().is_relative_to(p)
        return m
    spec=importlib.util.spec_from_file_location('subject',p/c['path'])
    m=importlib.util.module_from_spec(spec)
    sys.modules['subject']=m
    spec.loader.exec_module(m)
    return m
def call(m,k,x,ref):
    if k in ('tree','comb','flash','radix'):return list(getattr(m,k+'_sort')(x))
    if k=='wiggle':
        before=sorted(x)
        w=m.wiggle_sort(x)
        return sorted(w)==before and all((a<=b if i%2==0 else a>=b) for i,(a,b) in enumerate(zip(w,w[1:])))
    if k=='range':return m.search_range(x,8 if ref else 1)
    if k=='last':return m.last_index_of(x,1)
    if k=='stack':
        ok=m.is_sorted(x)
        return [ok,x if ok else None]
    if k in ('mean','median','scale'):return getattr(m,k)(iter(x))
    if k=='pull':return m.pull_at(x,5)
    if k in ('split0','splitneg'):return m.split(x,sep=None if ref else 0,maxsplit=0 if k=='split0' else -1)
    if k=='indexed':
        v=m.IndexedSet(x)
        if ref:v.pop(2)
        try:return ['item',v[-10 if ref else -3]]
        except IndexError:return ['error','IndexError']
    raise KeyError(k)
class Limit(BaseException):pass
def run(m,k,x,ref):
    count=0
    def guard(frame,event,arg):
        nonlocal count
        count+=1
        if count>100000:raise Limit()
        return guard
    sys.settrace(guard)
    try:
        value=call(m,k,list(x),ref)
        return ['ok',value]
    except Limit:return ['limit',None]
    except Exception as e:return ['exception',type(e).__name__]
    finally:sys.settrace(None)
if __name__=='__main__':
    k,role=sys.argv[1:]
    with contextlib.redirect_stdout(io.StringIO()):
        module=load(k,role)
        values=[run(module,k,x,ref) for x,ref in json.load(sys.stdin)]
    print(json.dumps(values,allow_nan=False))

import inspect,sys,contextlib,json,os,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'.sources'
OUT=ROOT/'evidence'
OUT.mkdir(exist_ok=True)
PROJECTS=['thefuzz','more-itertools','natsort']
sys.path[:0]=[str(SRC/k) for k in PROJECTS]
FUZZ='token_sort_ratio partial_token_sort_ratio token_set_ratio partial_token_set_ratio QRatio WRatio UQRatio UWRatio'.split()
MUTANTS=[('thefuzz',f,o,False) for f in FUZZ for o in ('force_ascii','full_process') if not (f.startswith('U') and o=='force_ascii')]
MUTANTS += [('more-itertools',f,o,v) for f,o,v in (
    ('is_sorted','reverse',True),('is_sorted','strict',True),('intersperse','n',2),
    ('substrings_indexes','reverse',True),('windowed','step',2),('spy','n',2),('circular_shifts','steps',2))]
MUTANTS += [('natsort',f,'reverse',True) for f in
            'natsorted index_natsorted humansorted index_humansorted realsorted index_realsorted'.split()]
def target(idx):
    import subjects
    k,f,o,v=MUTANTS[idx]
    module={'thefuzz':subjects.f,'more-itertools':subjects.m,'natsort':subjects.n}[k]
    assert Path(module.__file__).resolve().is_relative_to((SRC/k).resolve())
    return getattr(module,f)
@contextlib.contextmanager
def mutation(idx):
    if idx==-1:
        yield
        return
    k,f,o,v=MUTANTS[idx]
    fn=target(idx)
    args=list(inspect.signature(fn).parameters)
    old=fn.__defaults__
    pos=args.index(o)-len(args)
    assert old and -len(old)<=pos<0 and old[pos]!=v
    update=list(old)
    update[pos]=v
    try:
        fn.__defaults__=tuple(update)
        assert inspect.signature(fn).parameters[o].default==v
        yield
    finally:
        fn.__defaults__=old
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

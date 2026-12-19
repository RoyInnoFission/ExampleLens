"""Blind mechanical extraction of literal keyword changes. Never execute patch code."""
import ast,difflib,hashlib,json,re,sys,warnings
from pathlib import Path
BASE=Path(__file__).resolve().parent
E=BASE/'evidence'
E.mkdir(exist_ok=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lock():
    return {str(p.relative_to(BASE.parent).as_posix()):digest(p) for p in
            [BASE/'history_mine.py',BASE/'historical.py',BASE/'historical-plan.md',BASE.parent/'search.py',BASE.parent/'targets.py']}
def changes(line):
    try:tree=ast.parse(line.strip())
    except (SyntaxError,ValueError):return {}
    result={}
    for c in ast.walk(tree):
        if not isinstance(c,ast.Call) or not isinstance(c.func,ast.Attribute):continue
        if not c.func.attr in FUNCTIONS:continue
        vals={}
        for kw in c.keywords:
            if kw.arg in OPTIONS:
                try:v=ast.literal_eval(kw.value)
                except (ValueError,TypeError,SyntaxError):continue
                if type(v) in (int,bool,str,float,type(None)):vals[kw.arg]=v
        key=ast.unparse(c.func)
        reduced=ast.dump(ast.Call(func=c.func,args=c.args,keywords=[kw for kw in c.keywords if kw.arg not in vals]))
        result[(key,reduced)]=vals
    return result

FUNCTIONS=set('sum mean average product prod std var max min amax amin median any all argmin argmax argsort sort quantile percentile nanmedian nanmean nanstd nanvar cumsum diff unique concatenate stack ravel reshape squeeze clip round repeat take rank value_counts dropna drop_duplicates duplicated nunique sort_values shift corr cov groupby merge fillna reindex rolling'.split())
OPTIONS=set('axis skipna ddof keepdims keep ascending dropna sort ignore_index method interpolation normalize periods side order numeric_only min_count how closed center observed as_index bias'.split())
def scan(patch):
    filename=None
    hunk=0
    minus=[]
    plus=[]
    for line in patch.splitlines()+['@@']:
        if line.startswith(('diff --git','@@','+++ ')):
            if filename is not None and len(minus)==len(plus):
                for a,b in zip(minus,plus):
                    old=changes(a);new=changes(b)
                    for key in sorted(old.keys()&new.keys()):
                        da,db=old[key],new[key]
                        changed=[k for k in da.keys()|db.keys() if repr(da.get(k,'DEFAULT'))!=repr(db.get(k,'DEFAULT'))]
                        if len(changed)==1:
                            opt=changed[0]
                            yield dict(path=filename,hunk=hunk,api=key[0],option=opt,before=da.get(opt,'DEFAULT'),after=db.get(opt,'DEFAULT'),
                                       pair=hashlib.sha256((a+'\n'+b).encode()).hexdigest())
            minus=[];plus=[]
            if line.startswith('+++ '):
                f=line[4:].removeprefix('b/')
                filename=f if f.endswith('.py') and not re.search(r'(^|/)(test|tests|test_|testing|docs?)',f) else None
            if line.startswith('@@'):hunk+=1
        elif line.startswith('-') and not line.startswith('---'):minus.append(line[1:])
        elif line.startswith('+'):plus.append(line[1:])
def main():
    f=E/'historical-lock.json'
    if sys.argv[1]=='lock':
        with f.open('x') as out:json.dump(lock(),out,indent=2)
        print(digest(f));return
    assert json.loads(f.read_text())==lock()
    import pyarrow.parquet as pq
    entries=[]
    info={}
    for split in ('test','train','dev'):
        p=BASE/(split+'.parquet')
        a=pq.read_table(p,columns=['repo','instance_id','patch','base_commit'])
        count=0
        for r in a.to_pylist():
            if r['repo'].split('/')[-1] not in {'scikit-learn','matplotlib','xarray','seaborn','astropy','statsmodels','scipy','numpy','pandas','scikit-image','sympy'}:continue
            count+=1
            entries.extend(dict(split=split,id=r['instance_id'],repo=r['repo'],base=r['base_commit'],**case) for case in scan(r['patch']))
        info[split]=dict(sha256=digest(p),rows=a.num_rows,screened=count)
    (E/'changes.json').write_text(json.dumps(dict(info=info,cases=entries),indent=1))
    print('Scanned all splits')
if __name__=='__main__':
    warnings.simplefilter('ignore')
    main()

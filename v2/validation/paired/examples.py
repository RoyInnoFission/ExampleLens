"""Read numeric literals from relevant tests and doctests on the parent, never execute them."""
import ast,re,json,math
from download import S,H,get,sha
NAMES=dict(tree='tree_sort',comb='comb_sort',flash='flash_sort',wiggle='wiggle_sort',range='search_range',stack='is_sorted',radix='radix_sort',last='last_index_of',mean='mean',median='median',scale='scale',split0='split',splitneg='split',pull='pull_at',indexed='IndexedSet')
def norm(s):return s.replace('_','').lower()
def scan(src,fn,tests):
    for n in ast.walk(ast.parse(src)):
        if not isinstance(n,(ast.ClassDef,ast.FunctionDef)):continue
        if tests and not (isinstance(n,ast.FunctionDef) and n.name.startswith('test') and norm(fn) in norm(n.name)):continue
        if not tests and n.name!=fn:continue
        if tests:
            for a in ast.walk(n):
                if isinstance(a,ast.Call) and (getattr(a.func,'id','') or getattr(a.func,'attr',''))==fn and a.args:
                    yield a.lineno,a.args[0]
        else:
            for j,line in enumerate(src.splitlines()[n.lineno-1:n.end_lineno],n.lineno):
                if '>>>' not in line or fn+'(' not in line:continue
                try:r=ast.parse(line.split('>>>',1)[1].strip())
                except SyntaxError:continue
                for a in ast.walk(r):
                    if isinstance(a,ast.Call) and (getattr(a.func,'id','') or getattr(a.func,'attr',''))==fn and a.args:
                        yield j,a.args[0]
def examples():
    d=json.loads((H/'sources.json').read_text())
    record={}
    for k,c in d.items():
        file=c['path']
        other={'stack':'tests/test_stack.py','radix':'tests/test_sort.py','range':'tests/test_search.py'}.get(k,'tests/test_'+file.split('/')[-1])
        vals=[];sources={}
        for path in ([file] if k in ('tree','comb','flash','wiggle') else [file,other]):
            dst=S/k/'old'/file if path==file else S/k/'parent-test.txt'
            if not dst.exists():
                try:dst.write_bytes(get("https://raw.githubusercontent.com/{}/{}/{}".format(c['repo'],c['old'],path)))
                except Exception as e:
                    if getattr(e,'code',0)==404:sources[path]='absent';continue
                    raise
            sources[path]=sha(dst.read_bytes())
            for line,a in scan(dst.read_text(encoding='utf8'),NAMES[k],path!=file):
                try:v=ast.literal_eval(a)
                except (ValueError,TypeError):continue
                if type(v) not in (list,tuple) or not 2<=len(v)<=20:continue
                if not all(type(b) in (int,float) and math.isfinite(b) and abs(b)<=10000 for b in v):continue
                if list(v) not in [e['values'] for e in vals]:vals.append(dict(values=list(v),path=path,line=line))
        print(k,len(vals))
        record[k]=dict(inputs=vals,sources=sources)
    out=H/'examples.json'
    if out.exists():assert json.loads(out.read_text())==record
    else:out.write_text(json.dumps(record,indent=1))
if __name__=='__main__':examples()

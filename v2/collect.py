"""Read public source archives as bytes only. No installation, extraction or execution."""
import ast, csv, hashlib, io, json, math, re, tarfile, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PROJECTS = """seaborn 0.13.2
xarray 2024.10.0
networkx 3.4.2
matplotlib 3.9.2
statsmodels 0.14.4
patsy 1.0.1
scikit-image 0.24.0
dask 2024.12.1
astropy 6.1.7
librosa 0.10.2.post1
h5py 3.12.1
pint 0.24.4
lifelines 0.30.0
arviz 0.20.0
shapely 2.0.6
sympy 1.13.3
plotnine 0.14.3
bokeh 3.6.2
scikit-optimize 0.10.2
imbalanced-learn 0.13.0"""
D=Path('data')
def digest(b):
    return hashlib.sha256(b).hexdigest()

def get(url, limit):
    with urllib.request.urlopen(url,timeout=90) as r:
        b=r.read(limit+1)
        if len(b)>limit: raise ValueError('size cap')
        return b

def mine(spec):
    name,version=spec.split()
    path=D/(name+'.json')
    if path.exists(): return
    info=json.loads(get(f'https://pypi.org/pypi/{name}/{version}/json',3000000))
    src=next(f for f in info['urls'] if f['packagetype']=='sdist' and f['filename'].endswith('.tar.gz'))
    if not src['url'].startswith('https://files.pythonhosted.org/'): raise ValueError('unexpected host')
    b=get(src['url'],120000000)
    if digest(b)!=src['digests']['sha256']: raise ValueError(name)
    values={}
    sites=[]
    files=0
    with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as z:
        for m in z:
            if not m.isfile() or not m.name.endswith('.py') or m.size>2000000:continue
            files+=1
            file=m.name.split('/',1)[-1]
            for no,line in enumerate(z.extractfile(m),1):
                if len(line)>1500: continue
                for found in re.finditer(rb'\[([0-9.eE+, \t-]{5,160})\]',line):
                    try:
                        x=ast.literal_eval(found[0].decode())
                        if not 3<=len(x)<=8 or not all(type(i) in (int,float) and math.isfinite(i) and abs(i)<=1000 for i in x):continue
                        v=tuple(map(float,x))
                        if len(set(v))>=2:
                            values.setdefault(v,[file,no,found.start()+1])
                    except (ValueError,SyntaxError,OverflowError,TypeError): pass
                # Actual single-line, explicit API calls in tests. Restrict to simple NumPy literals.
                if b'np.' not in line or 'test' not in file.lower() or b'[' not in line:continue
                try:
                    node=ast.parse(line.decode().strip())
                except (SyntaxError,UnicodeError):continue
                for c in ast.walk(node):
                    if not (isinstance(c,ast.Call) and isinstance(c.func,ast.Attribute)
                            and isinstance(c.func.value,ast.Name) and c.func.value.id=='np'
                            and len(c.args)==1 and not c.keywords):continue
                    if c.func.attr not in ('sum','prod','mean','var','std','median','min','max','any','all','unique','sort','cumsum','diff','argmax','argmin'):continue
                    try:x=ast.literal_eval(c.args[0])
                    except (ValueError,SyntaxError,TypeError):continue
                    if type(x) in (list,tuple) and 2<=len(x)<=12 and all(type(i) in (int,float) and abs(i)<=1000 for i in x):
                        sites.append([file,no,c.func.attr,x])
    keys=sorted(values,key=lambda x:digest(repr(x).encode()))[:600]
    doc=dict(name=name,version=version,url=src['url'],sha256=digest(b),files=files,unique=len(values),
             vectors=[[v,*values[v]] for v in keys],sites=sites)
    path.write_text(json.dumps(doc,allow_nan=False),encoding='utf8')
    print(name,files,len(values),len(sites),flush=True)

if __name__=='__main__':
    D.mkdir(exist_ok=True)
    def safe(s):
        try:mine(s)
        except Exception as e:print(s,str(e),flush=True)
    with ThreadPoolExecutor(3) as pool:list(pool.map(safe,PROJECTS.splitlines()))

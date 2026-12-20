from pathlib import Path
import csv,io,sys,hashlib,gzip,json,collections,itertools
from collections import Counter,defaultdict
H=Path(__file__).resolve().parent
def enc(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def put(n,b):
    p=H/n
    if p.exists():
        if p.read_bytes()!=b:raise ValueError('Would change '+n)
    else:p.write_bytes(b)
def save(n,x):put(n,gzip.compress(enc(x),mtime=0) if n.endswith('.gz') else enc(x))
def read(n):
    b=(H/n).read_bytes()
    return json.loads(gzip.decompress(b) if n.endswith('.gz') else b)
def tab(n,data):
    s=io.StringIO(newline='')
    a=csv.DictWriter(s,fieldnames=list(data[0]),lineterminator='\n')
    a.writeheader();a.writerows(data);put(n,s.getvalue().encode('utf8'))
def rows(n):return list(csv.DictReader((H/n).read_text('utf8').splitlines()))
def lock(n,names):save(n,{k:digest((H/k).read_bytes()) for k in names})
def check(n):
    for k,d in read(n).items():
        if digest((H/k).read_bytes())!=d:raise ValueError(k)

from pathlib import Path
import hashlib,json,sys,re,csv,io,collections,itertools,math,statistics
from collections import Counter,defaultdict
H=Path(__file__).resolve().parent
W=Path.cwd()
def enc(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def read(n):return json.loads((H/n).read_bytes())
def put(n,b):
    p=H/n
    if p.is_file():
        if p.read_bytes()!=b:raise ValueError('Different '+n)
    else:p.write_bytes(b)
def save(n,x):put(n,enc(x))
def lock(n,files):
    save(n,{x:sha((H/x).read_bytes()) for x in files})
    print(n,sha((H/n).read_bytes()),flush=True)
def verify(n):
    for f,x in read(n).items():
        if sha((H/f).read_bytes())!=x:raise ValueError(f)
def write(n,rows):
    s=io.StringIO(newline='')
    a=csv.DictWriter(s,fieldnames=list(dict.fromkeys(k for row in rows for k in row)),lineterminator='\n')
    a.writeheader();a.writerows(rows);put(n,s.getvalue().encode())
def rows(n):
    with (H/n).open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))

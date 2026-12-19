from pathlib import Path
import csv,json,gzip,hashlib,sys,io
H=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def encode(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()
def read(n):
    b=(H/n).read_bytes()
    return json.loads(gzip.decompress(b) if str(n).endswith('.gz') else b)
def save(n,x):
    p=H/n;b=encode(x)
    if str(n).endswith('.gz'):b=gzip.compress(b,compresslevel=6,mtime=0)
    p.parent.mkdir(exist_ok=True,parents=True)
    if p.exists():
        if p.read_bytes()!=b:raise ValueError(n)
    else:p.write_bytes(b)
def lock(n,ls):
    save(n,{f:sha((H/f).read_bytes()) for f in ls})
    print(n,sha((H/n).read_bytes()),flush=True)
def verify(n):
    for f,h in read(n).items():
        if sha((H/f).read_bytes())!=h:raise ValueError(f)
if __name__=='__main__':
    lock('freeze.json',['protocol.md','common9.py','lens9.py','../v4/external/sample.json','../v5/sample.json','../v6/roster.json'])

from pathlib import Path
import hashlib,json,sys
H=Path(__file__).resolve().parent
V=H.parent/'v2'
def snapshot():
    files=[H/k for k in ('protocol.md','lens3.py','evaluate.py','development.json','lock.py')]
    files+=[V/k for k in ('search.py','targets.py','validation/paired/frozen.py','validation/paired/paired-results.json')]
    return {p.relative_to(H.parent).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
def check():
    assert snapshot()==json.loads((H/'freeze.json').read_text())
if __name__=='__main__':
    f=H/'freeze.json'
    if not f.exists():
        with f.open('x') as out:json.dump(snapshot(),out,indent=2)
    check()
    print(hashlib.sha256(f.read_bytes()).hexdigest())

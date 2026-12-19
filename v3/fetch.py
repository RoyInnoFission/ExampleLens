"""Get public revisions, extract only local module closures and test text."""
from pathlib import Path
import hashlib,io,tarfile,urllib.request,posixpath,json,re,sys,time
from concurrent.futures import ThreadPoolExecutor
H=Path(__file__).resolve().parent
S=H/'.sources'
def fetch(url):
    for retry in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'ExampleLens-commit-replay'})
            with urllib.request.urlopen(req,timeout=55) as r:return r.read(30000000)
        except Exception:
            if retry==2:raise
            time.sleep(2)
def sha(b):return hashlib.sha256(b).hexdigest()
def grab(k):
    c=cases[k]
    repo=c['repo']
    path=S/k
    path.mkdir(parents=True,exist_ok=True)
    parent=path/'parent.txt'
    if 'old' not in c:
        if not parent.exists():
            r=json.loads(fetch(f"https://api.github.com/repos/{repo}/commits/{c['fix']}"))
            assert r['sha']==c['fix']
            parent.write_text(r['parents'][0]['sha'])
        c['old']=parent.read_text()
    for role in ['old','fix']:
        rev=c[role]
        dest=path/role
        assert re.fullmatch('[0-9a-f]{40}',rev)
        if not (dest/'ready').exists():
            raw=fetch(f'https://codeload.github.com/{repo}/tar.gz/{rev}')
            with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
                files={m.name.split('/',1)[1]:m for m in t if m.isfile() and '/' in m.name and m.name.endswith('.js')}
                q=[c['file']]
                if k=='drop':q.append('source/dropLast.js')
                done=set()
                while q:
                    name=q.pop()
                    if name in done:continue
                    done.add(name)
                    assert name in files,name
                    p=dest/name
                    assert p.resolve().is_relative_to(dest.resolve())
                    p.parent.mkdir(parents=True,exist_ok=True)
                    b=t.extractfile(files[name]).read()
                    p.write_bytes(b)
                    if '/' not in name:continue
                    for ref in re.findall(r"(?:\bfrom\s*|\brequire\s*\(\s*|\bimport\s*)['\"](\.[^'\"]+)['\"]",b.decode()):
                        f=posixpath.normpath(posixpath.join(posixpath.dirname(name),ref))
                        q.append(f if f.endswith('.js') else f+'.js')
                if c['test'] in files:
                    (dest/'example.txt').write_bytes(t.extractfile(files[c['test']]).read())
                (dest/'ready').write_text(rev)
        assert (dest/'ready').read_text()==rev
        digest={p.relative_to(dest).as_posix():sha(p.read_bytes()) for p in sorted(dest.rglob('*')) if p.is_file() and p.name!='ready'}
        if role+'_files' in c:assert digest==c[role+'_files']
        c[role+'_files']=digest
    assert c['old_files']!=c['fix_files']
    print(k,len(c['old_files']),len(c['fix_files']),flush=True)
if __name__=='__main__':
    manifest=H/'sources.json'
    cases=json.loads((manifest if manifest.exists() else H/'roster.json').read_text(encoding='utf8'))
    with ThreadPoolExecutor(4) as ex:
        r={k:ex.submit(grab,k) for k in cases}
        for k,f in r.items():
            if f.exception():print(k,repr(f.exception())[:150])
    if any(f.exception() for f in r.values()):sys.exit(1)
    if not manifest.exists():manifest.write_text(json.dumps(cases,indent=1))

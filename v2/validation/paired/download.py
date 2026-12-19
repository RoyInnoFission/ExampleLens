"""Fetch pinned public sources without running installation hooks."""
from pathlib import Path
import json,hashlib,urllib.request,io,tarfile,concurrent.futures,time,sys
H=Path(__file__).resolve().parent
S=H/'.sources'
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ExampleLens-replication'}),timeout=35) as f:
                return f.read(14000000)
        except Exception:
            if i==2:raise
            time.sleep(2)
def sha(b):return hashlib.sha256(b).hexdigest()
def one(item):
    key,c=item
    repo=c['repo']
    fix=c['fix']
    p=S/key
    p.mkdir(exist_ok=True,parents=True)
    if 'old' not in c:
        meta=p/'parent.txt'
        if not meta.exists():
            r=json.loads(get(f'https://api.github.com/repos/{repo}/commits/{fix}'))
            assert r['sha']==fix
            meta.write_text(r['parents'][0]['sha'])
        c['old']=meta.read_text()
    for role in ['old','fix']:
        prefix=p/role
        prefix.mkdir(exist_ok=True)
        rev=c[role]
        assert len(rev)==40 and int(rev,16)>0
        if not (prefix/c['path']).exists():
            if repo=='dgilland/pydash':
                with tarfile.open(fileobj=io.BytesIO(get(f'https://codeload.github.com/{repo}/tar.gz/{rev}')),mode='r:gz') as t:
                    for m in t:
                        parts=m.name.split('/')[1:]
                        if m.isfile() and parts[:2]==['src','pydash'] and parts[-1].endswith('.py'):
                            dst=prefix.joinpath(*parts)
                            assert dst.resolve().is_relative_to(prefix.resolve())
                            dst.parent.mkdir(exist_ok=True,parents=True)
                            dst.write_bytes(t.extractfile(m).read())
            else:
                dst=prefix/c['path']
                dst.parent.mkdir(exist_ok=True,parents=True)
                dst.write_bytes(get(f"https://raw.githubusercontent.com/{repo}/{rev}/{c['path']}"))
        assert (prefix/c['path']).exists()
        files={f.relative_to(prefix).as_posix():sha(f.read_bytes()) for f in sorted(prefix.rglob('*.py'))}
        if role+'_files' in c:assert c[role+'_files']==files
        c[role+'_files']=files
    assert c['old_files'][c['path']]!=c['fix_files'][c['path']]
    print(key,'verified',flush=True)
    return c
if __name__=='__main__':
    manifest=H/'sources.json'
    d=json.loads((manifest if manifest.exists() else H/'selection.json').read_text(encoding='utf8'))
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        jobs={k:pool.submit(one,(k,v)) for k,v in d.items()}
        for k,f in jobs.items():
            if f.exception():print(k,str(f.exception())[:170])
    if any(f.exception() for f in jobs.values()):sys.exit(1)
    if not manifest.exists():manifest.write_text(json.dumps(d,indent=1),encoding='utf8')

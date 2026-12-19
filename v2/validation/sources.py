"""Get only pinned, verified sources into a fresh local directory. No setup scripts."""
import hashlib,json,urllib.request,tarfile,io,zipfile
from pathlib import Path,PurePosixPath
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
PACKS={'thefuzz':'0.19.0','more-itertools':'10.5.0','natsort':'8.4.0','addict':'2.4.0','toolz':'1.0.0'}
def sha(b):
    return hashlib.sha256(b).hexdigest()
def get(url):
    with urllib.request.urlopen(url,timeout=60) as f:return f.read(20000000)
def source(k):
    version=PACKS[k]
    info=json.loads(get('https://pypi.org/pypi/'+k+'/'+version+'/json'))
    item=next(d for d in info['urls'] if d['packagetype']=='sdist')
    assert item['url'].startswith('https://files.pythonhosted.org/')
    b=get(item['url'])
    assert sha(b)==item['digests']['sha256']
    path=ROOT/'.sources'/k
    path.mkdir(parents=True,exist_ok=True)
    def output(name,data):
        parts=PurePosixPath(name).parts[1:]
        if not parts:return
        assert all(x not in ('..','.') and ':' not in x and '\\' not in x for x in parts)
        p=path.joinpath(*parts)
        assert p.resolve().is_relative_to(path.resolve())
        p.parent.mkdir(parents=True,exist_ok=True)
        if p.exists():assert p.read_bytes()==data
        else:p.write_bytes(data)
    if item['filename'].endswith('.zip'):
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            for f in z.infolist():
                if not f.is_dir():output(f.filename,z.read(f))
    else:
        with tarfile.open(fileobj=io.BytesIO(b)) as z:
            for f in z:
                if f.isfile():output(f.name,z.extractfile(f).read())
    meta={'name':k,'version':version,'url':item['url'],'sha256':sha(b)}
    print(k,len(list(path.rglob('test*.py'))),flush=True)
    (ROOT/'.sources'/(k+'.json')).write_text(json.dumps(meta,indent=2))
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(source,['thefuzz','more-itertools','natsort']))

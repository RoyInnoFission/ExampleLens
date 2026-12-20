from acquire import *
from pathlib import Path
jsnames=['fast-json-patch','rfc6902','json8-patch','jiff']
def www(url):
    if not url.startswith(('https://pypi.org/pypi/','https://files.pythonhosted.org/')):raise ValueError('origin')
    with urllib.request.urlopen(url,timeout=20) as z:b=z.read(2000001)
    if len(b)>2000000:raise ValueError('oversize')
    return b
def pypi(name):
    m=json.loads(www('https://pypi.org/pypi/'+name+'/json'))
    result=[]
    for v,ls in m['releases'].items():
        if not re.fullmatch(r'[0-9]+\.[0-9]+(?:\.[0-9]+)?',v):continue
        f=next((x for x in ls if x['filename'].endswith('none-any.whl')),None) or next((x for x in ls if x['filename'].endswith('.tar.gz')),None)
        if not f or not '2013'<=f['upload_time'][:4]<='2025':continue
        result.append(dict(key=name+'@'+v,pkg=name,ver=v,date=f['upload_time'],url=f['url'],sha256=f['digests']['sha256']))
    return sorted(result,key=lambda r:tuple(map(int,r['ver'].split('.'))))
def pyarchive(r,root):
    try:
        b=www(r['url'])
        assert digest(b)==r['sha256']
        (root/(r['key']+'.tgz')).write_bytes(b)
        return dict(r,size=len(b))
    except Exception as e:return dict(r,error=str(e)[:80])
if __name__=='__main__':
    root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
    check('record-lock.json')
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        if (H/'record-roster.json').exists():rs=read('record-roster.json')
        else:
            rs=[r for li in ex.map(versions,jsnames) for r in li]+pypi('jsonpatch')+[r for r in pypi('jsonpointer') if r['ver']=='3.0.0']
            save('record-roster.json',rs)
        print(Counter(r['pkg'] for r in rs),flush=True)
        def fetchone(r):return (fetch if r['pkg'] in jsnames else pyarchive)(r,root)
        out=list(ex.map(fetchone,rs))
        print(sum(r.get('size',0) for r in out),Counter(r.get('error') for r in out))
        save('record-archives.json',out)

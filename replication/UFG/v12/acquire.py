"""Download public release archives as data only. No installs or lifecycle scripts."""
from base12 import *
import re,tarfile,urllib.request,time,base64,concurrent.futures
names=['earcut','diff','fast-diff','js-yaml','yamljs','fraction.js','lz-string']
fixtures='https://codeload.github.com/mapbox/earcut/tar.gz/refs/tags/v3.0.2'
def get(url,cap=6000000):
    if not url.startswith(('https://registry.npmjs.org/','https://codeload.github.com/mapbox/earcut/')):raise ValueError(url)
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ExampleLens-Research'}),timeout=25) as f:data=f.read(cap+1)
            if len(data)>cap:raise ValueError('size')
            return data
        except Exception as e:
            if isinstance(e,ValueError) or i==2 or getattr(e,'code',0)==404:raise
            time.sleep(1)
def versions(n):
    obj=json.loads(get('https://registry.npmjs.org/'+n))
    out=[]
    for v,d in obj['versions'].items():
        if not re.fullmatch(r'\d+\.\d+\.\d+',v):continue
        ts=obj['time'][v]
        if '2013'<=ts[:4]<='2025':
            a=d['dist']
            out.append(dict(key=n+'@'+v,pkg=n,ver=v,date=ts,url=a['tarball'].replace('http://','https://'),
                sha1=a['shasum'],integrity=a.get('integrity'),revision=d.get('gitHead','')))
    return sorted(out,key=lambda r:tuple(map(int,r['ver'].split('.'))))
def fetch(r,root):
    try:
        p=root/(r['key']+'.tgz')
        b=p.read_bytes() if p.exists() else get(r['url'],2000000)
        assert hashlib.sha1(b).hexdigest()==r['sha1']
        if r['integrity']:
            algo,value=r['integrity'].split('-',1)
            assert hashlib.new(algo,b).digest()==base64.b64decode(value)
        if not p.exists():p.write_bytes(b)
        return dict(r,sha256=digest(b),size=len(b))
    except Exception as e:return dict(r,error=type(e).__name__+': '+str(e)[:90])
def source():
    b=get(fixtures,18000000);raw={}
    with tarfile.open(fileobj=io.BytesIO(b)) as z:
        for t in z:
            if not t.isfile() or not re.search(r'/test/fixtures/[^/]+\.json$',t.name) or t.size>150000:continue
            raw[t.name.split('/')[-1]]=json.load(z.extractfile(t))
    print(len(raw),len(b))
    assert raw
    save('fixtures.gz',raw);save('geometry-source.json',dict(url=fixtures,digest=digest(b)))
if __name__=='__main__':
    root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True);pkg=sys.argv[2]
    if pkg=='list':
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            roster=[x for sub in ex.map(versions,names) for x in sub]
        print(Counter(r['pkg'] for r in roster));save('roster.json',roster)
        source()
    elif pkg=='fixtures':source()
    else:
        assert pkg in names
        check('method-lock.json')
        r=[a for a in read('roster.json') if a['pkg']==pkg]
        with concurrent.futures.ThreadPoolExecutor(4) as ex:
            rr=list(ex.map(lambda x:fetch(x,root),r))
        print(pkg,len(rr),sum(a.get('size',0) for a in rr),Counter(a.get('error') for a in rr))
        save(pkg+'-archives.json',rr)

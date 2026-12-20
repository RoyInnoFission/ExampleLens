"""Download public data only. Never extract or execute package code here."""
import sys,json,urllib.request as net,hashlib,base64,re,concurrent.futures as cf,time
from pathlib import Path
D=Path(sys.argv[1]);D.mkdir(parents=True,exist_ok=True)
NAMES=['grapheme-splitter','graphemer','grapheme-breaker','unicode-segmenter','graphemesplit','grapheme-cluster-break','grapheme-split','grapheme-stream','@stdlib/string-base-grapheme-clusters','grapheme-utils']
PY=['grapheme','graphemeu','uniseg','ugrapheme']
VERS=['10.0.0','11.0.0','12.0.0','13.0.0','14.0.0','15.0.0','15.1.0','16.0.0','17.0.0']
def fetch(url):
    if not url.startswith(('https://www.unicode.org/','https://registry.npmjs.org/','https://pypi.org/','https://files.pythonhosted.org/')):raise ValueError(url)
    for i in range(3):
        try:
            with net.urlopen(net.Request(url,headers={'User-Agent':'ExampleLens/11.1 research'}),timeout=20) as r:b=r.read(8000001)
            if len(b)>8000000:raise ValueError('limit')
            return b
        except Exception as e:
            if getattr(e,'code',0)==404 or i==2:raise
            time.sleep(1)
def meta(name):
    if name in VERS:return 'https://www.unicode.org/Public/'+name+'/ucd/auxiliary/GraphemeBreakTest.txt'
    if name=='license':return 'https://www.unicode.org/license.txt'
    if name in PY:return 'https://pypi.org/pypi/'+name+'/json'
    return 'https://registry.npmjs.org/'+name.replace('/','%2f')
def data(name):
    d=D/(name.replace('/','_')+('.txt' if name in VERS+['license'] else '.json'))
    if not d.exists():d.write_bytes(fetch(meta(name)))
    if d.suffix=='.txt':
        print(name,d.stat().st_size,flush=True);return []
    m=json.loads(d.read_bytes());out=[]
    for v,z in m.get('releases',m.get('versions',{})).items():
        if not re.fullmatch(r'\d+\.\d+\.\d+',v):continue
        if name in PY:
            f=next((f for f in z if f['filename'].endswith('none-any.whl')),None)
            if not f:continue
            date=f['upload_time'];url=f['url'];sha=f['digests']['sha256'];size=f['size']
        else:
            date=m['time'][v];url=z['dist']['tarball'];sha=z['dist']['shasum'];size=0
        if date[:4]>'2025':continue
        out.append(dict(name=name,ver=v,key=name.replace('/','_')+'@'+v,lang='python' if name in PY else 'js',date=date,url=url,digest=sha,size=size))
    print(name,len(out),sum(r['size'] for r in out),flush=True);return out
def archive(r):
    dest=D/(r['key']+'.bin')
    if r['size']>3000000:raise ValueError('size')
    b=dest.read_bytes() if dest.exists() else fetch(r['url'])
    if len(b)>3000000:raise ValueError('size')
    assert hashlib.new('sha1' if r['lang']=='js' else 'sha256',b).hexdigest()==r['digest']
    if not dest.exists():dest.write_bytes(b)
    return hashlib.sha256(b).hexdigest()
if __name__=='__main__':
    mode=sys.argv[2];out=[];err={}
    if mode=='meta':items=NAMES+PY+VERS+['license']
    else:items=json.loads((D/'roster.json').read_bytes())
    with cf.ThreadPoolExecutor(5) as pool:
        jobs=[pool.submit(data if mode=='meta' else archive,it) for it in items]
        for it,f in zip(items,jobs):
            try:
                if mode=='meta':out.extend(f.result())
                else:out.append(dict(it,sha256=f.result()))
            except Exception as e:err[it if mode=='meta' else it['key']]=str(e)
    (D/('roster.json' if mode=='meta' else 'packages.json')).write_text(json.dumps(out,sort_keys=True),encoding='utf8')
    (D/(mode+'-errors.json')).write_text(json.dumps(err),encoding='utf8')
    print(len(out),len(err),str(err)[:350])

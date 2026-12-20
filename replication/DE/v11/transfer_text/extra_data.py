"""Follow-up cohort selected after D. Download as inert files only."""
from get_data import *
from core import X
targets=['pyuegc','what2-grapheme','graphemeu','uniseg','unicode-segmenter']
def new(n):
    m=D/(n+'.json')
    if not m.exists():m.write_bytes(fetch('https://pypi.org/pypi/'+n+'/json'))
    z=json.loads(m.read_bytes());out=[]
    for v,p in z.get('releases',z.get('versions',{})).items():
        if not re.fullmatch(r'\d+\.\d+\.\d+',v):continue
        if isinstance(p,list):
            t=next((t for t in p if t['filename'].endswith('none-any.whl')),None)
            if not t:continue
            date=t['upload_time'];url=t['url'];h=t['digests']['sha256'];size=t['size'];lang='python'
        else:
            date=z['time'][v];url=p['dist']['tarball'];h=p['dist']['shasum'];size=0;lang='js'
        if date[:10]>'2026-09-30' or (n in targets[2:] and date[:4]<'2026'):continue
        out.append(dict(name=n,ver=v,key=n+'@'+v,date=date,lang=lang,url=url,digest=h,size=size))
    return sorted(out,key=lambda r:r['date'])
def cache(n,url):
    f=D/n
    if not f.exists():f.write_bytes(fetch(url))
    return hashlib.sha256(f.read_bytes()).hexdigest()
if __name__=='__main__':
    urls={'emoji-test.txt':'https://www.unicode.org/Public/emoji/15.1/emoji-test.txt'}
    for v in VERS:
        urls[v+'-gcb.txt']='https://www.unicode.org/Public/'+v+'/ucd/auxiliary/GraphemeBreakProperty.txt'
        if v>='13.0.0':urls[v+'-ep.txt']='https://www.unicode.org/Public/'+v+'/ucd/emoji/emoji-data.txt'
    allrows=[]
    with cf.ThreadPoolExecutor(5) as pool:
        futures={n:pool.submit(cache,n,u) for n,u in urls.items()}
        for n in targets:
            try:r=new(n)
            except Exception as e:
                print(n,str(e));continue
            ids=sorted(set([0,len(r)//2,len(r)-1])) if len(r)>12 else range(len(r))
            print(n,len(r),flush=True)
            allrows.extend(r[i] for i in ids)
        for r,j in zip(allrows,[pool.submit(archive,r) for r in allrows]):
            try:r['sha256']=j.result()
            except Exception as e:r['error']=str(e)
        entries={}
        for n,f in futures.items():
            try:entries[n]=dict(url=urls[n],digest=f.result())
            except Exception as e:print(n,str(e))
    (D/'newfiles.json').write_bytes(json.dumps([allrows,entries]).encode())

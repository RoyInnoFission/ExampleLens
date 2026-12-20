"""Read only public Unicode standard data. Keep range tables and provenance."""
from base12 import *
import concurrent.futures,urllib.request,time
vs=['10.0','11.0','12.0','13.0','14.0','15.0','15.1','16.0','17.0','18.0']
def download(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(url,timeout=25) as f:return f.read(4000000)
        except Exception:
            if i==2:raise
            time.sleep(1)
def parse(b,kind):
    ans=[]
    for line in b.decode('utf-8-sig').splitlines():
        s=line.split('#')[0].strip()
        if not s:continue
        fields=[t.strip() for t in s.split(';')]
        if kind=='ep' and fields[1]!='Extended_Pictographic':continue
        if kind=='incb' and fields[1]!='InCB':continue
        parts=fields[0].split('..')
        ans.append([int(parts[0],16),int(parts[-1],16),fields[-1]])
    return sorted(ans)
def fetch(v):
    ver=v+'.0';base='https://www.unicode.org/Public/'+ver+'/ucd/'
    urls={'break':base+'auxiliary/GraphemeBreakProperty.txt'}
    if v!='10.0':urls['ep']=base+'emoji/emoji-data.txt' if v>='13.0' else 'https://www.unicode.org/Public/emoji/'+v+'/emoji-data.txt'
    if v>='15.1':urls['incb']=base+'DerivedCoreProperties.txt'
    table={};src={}
    for kind,url in urls.items():
        b=download(url);table[kind]=parse(b,kind);assert table[kind]
        src[kind]=[url,digest(b)]
    return ver,table,src
if __name__=='__main__':
    if sys.argv[1]=='test':
        check('unicode-lock.json')
        u='https://www.unicode.org/Public/18.0.0/ucd/auxiliary/GraphemeBreakTest.txt'
        b=download(u);assert b'GraphemeBreakTest-18.0.0' in b[:100]
        save('new-suite.gz',dict(url=u,sha=digest(b),rows=[l.split('#')[0].strip() for l in b.decode().splitlines() if l.startswith('÷')]))
    else:
        with concurrent.futures.ThreadPoolExecutor(5) as ex:
            data={};s={}
            for v,j in [(v,ex.submit(fetch,v)) for v in vs]:
                try:
                    ver,table,src=j.result()
                    data[ver]=table;s[ver]=src;print(ver,flush=True)
                except Exception as e:print(v,str(e))
        if len(data)==len(vs):
            save('ucd-tables.gz',data);save('unicode-sources.json',s)
            put('UNICODE-LICENSE.txt',download('https://www.unicode.org/license.txt'))

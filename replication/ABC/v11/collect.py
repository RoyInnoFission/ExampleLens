"""Retrieve data only. No package scripts are installed or run."""
from common import *
from concurrent.futures import ThreadPoolExecutor
import urllib.request as u,time,base64
packages={'moment':[2],'dayjs':[1],'date-fns':[1,2,3,4],'luxon':[1,2,3],'simple-statistics':[1,2,3,4,5,6,7],'jstat':[1],'stats-lite':[1,2],'d3-array':[1,2,3]}
def get(url):
    if not url.startswith('https://registry.npmjs.org/'):raise ValueError(url)
    for i in range(4):
        try:
            with u.urlopen(url,timeout=35) as r:
                data=r.read(16000000)
                if len(data)>=16000000:raise ValueError('oversize')
                return data
        except Exception:
            if i==3:raise
            time.sleep(i+1)
def versions(name):
    a=json.loads(get('https://registry.npmjs.org/'+name))
    results=[]
    for v,val in a['versions'].items():
        if not re.fullmatch(r'\d+\.\d+\.\d+',v):continue
        t=a['time'].get(v,'')
        if not '2013'<=t[:4]<='2025' or int(v.split('.')[0]) not in packages[name]:continue
        dist=val['dist']
        results.append(dict(key=name+'@'+v,pkg=name,ver=v,t=t,tar=dist['tarball'].replace('http://','https://'),sri=dist.get('integrity'),sha1=dist['shasum'],commit=val.get('gitHead')))
    return sorted(results,key=lambda x:tuple(map(int,x['ver'].split('.'))))
def fetch(r):
    p=W/'archives'/(r['key']+'.tgz')
    data=p.read_bytes() if p.is_file() else get(r['tar'])
    if hashlib.sha1(data).hexdigest()!=r['sha1']:raise ValueError(p)
    if r['sri']:
        alg,v=r['sri'].split('-',1)
        if hashlib.new(alg,data).digest()!=base64.b64decode(v):raise ValueError(p)
    if not p.exists():p.write_bytes(data)
    return sha(data)
if __name__=='__main__':
    (W/'archives').mkdir(exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        records=read('releases.json') if (H/'releases.json').exists() else [x for z in pool.map(versions,packages) for x in z]
        print(Counter(r['pkg'] for r in records),flush=True)
        save('releases.json',records)
        dig={}
        for j,(r,h) in enumerate(zip(records,pool.map(fetch,records))):
            dig[r['key']]=h
            if j%50==0:print(j,flush=True)
        save('archives.json',dig);print('total',len(dig))

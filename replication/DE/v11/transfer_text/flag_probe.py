"""Targeted diagnosis outside the locked results. No cross-edition repair credit."""
from core import *
from replay import python
def probe(d):
    rows=readfile('roster.json')+readfile('followup.json')
    flag='\U0001f1ee\U0001f1f3'
    prompts=['','a',' ','\n','Hi!\n','\r\n','\t','A\0','Location: ','Location:\n','City\n ','x\u0301\n']
    out=[]
    for r in rows:
        if r['name']!='graphemeu':continue
        path=d/(r['key']+'.bin')
        assert sha(path.read_bytes())==r['sha256']
        xs=[p+flag for p in prompts]
        a,b=python(r,path,xs)
        assert a==b
        for p,z in zip(prompts,a):
            out.append(dict(release=r['key'],prefix=json.dumps(p),lengths=z,joined=int(z.split(',')[-1]=='2')))
    tab('flag.csv',out)
    for r in rows:
        if r['name']=='graphemeu':print(r['key'],[z['prefix'] for z in out if z['release']==r['key'] and not z['joined']])
if __name__=='__main__':probe(Path(sys.argv[1]).resolve())

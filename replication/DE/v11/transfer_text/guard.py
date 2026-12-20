"""Version-drift filter plus separate held-out emoji batch."""
from core import *
from plan import examples,infer,host
import unicodedata
def parse(p,ep=False):
    out={}
    for s in p.read_text(encoding='utf8').splitlines():
        line=s.split('#')[0].strip()
        if not line:continue
        ran,cat=map(str.strip,line.split(';')[:2])
        if ep and cat!='Extended_Pictographic':continue
        z=ran.split('..')
        for i in range(int(z[0],16),int(z[-1],16)+1):out[i]=cat
    return out
def changes(d,raw,extra,files):
    def signatures(v):
        g=parse(d/(v+'-gcb.txt'))
        ep=parse(d/(v+'-ep.txt'),True) if v+'-ep.txt' in files else {}
        return {c:(g.get(c,'Other'),c in ep) for c in chars}
    chars={ord(c) for xs in [*raw.values(),extra] for x in xs for c in x}
    std=signatures('17.0.0')
    out={}
    for v in raw:
        t=signatures(v)
        out[v]=sorted(c for c in chars if t[c][0]!=std[c][0] or
            (t[c][1]!=std[c][1] if v+'-ep.txt' in files else c==0x200d) or
            (v<'15.1.0' and unicodedata.combining(chr(c))==9))
    return out
def emoji(d,raw):
    blocked=set(''.join(t) for t in examples())
    for v in raw.values():blocked.update(v)
    strings=[]
    for line in (d/'emoji-test.txt').read_text(encoding='utf8').splitlines():
        z=line.split('#')[0]
        if ';' not in z:continue
        seq,kind=z.split(';')
        if kind.strip()=='fully-qualified':
            s=''.join(chr(int(c,16)) for c in seq.split())
            wrap='Hi!\n'+s+'\nOK'
            if s not in blocked and wrap not in blocked:strings.append(s)
    strings=list(dict.fromkeys(strings))
    edited=[s.replace('\u200d','\u0301\u200d') for s in strings if '\u200d' in s]
    full=strings+['Hi!\n'+s+'\nOK' for s in strings]+edited
    assert not blocked.intersection(full) and len(full)==len(set(full))
    return dict(n=len(strings),inputs=full,labels=[str(len(s)) for s in strings]+['1,1,1,1,'+str(len(s))+',1,1,1' for s in strings]+[str(len(s)) for s in edited])
def prepare(d):
    check('run-lock.json');check('forecast-lock.json')
    new,files=json.loads((d/'newfiles.json').read_bytes())
    for n,z in files.items():assert sha((d/n).read_bytes())==z['digest']
    raw=readfile('inputs.gz')
    em=emoji(d,raw)
    pool=[''.join(t) for t in examples()];xs=pool+em['inputs']
    ir=host(xs);pred=infer(xs,ir[-1])
    writefile('emoji.gz',em);writefile('emoji-forecast.gz',dict(host=ir,**pred))
    writefile('properties.json',files);writefile('drift.json',changes(d,raw,em['inputs'],files))
    for r in new:
        r['edition']='16.0.0' if r['name']=='pyuegc' else '18.0.0' if r['key']=='graphemeu@0.11.0' else '17.0.0'
        r['reason']=r.get('error','') or ('outside editions' if r['edition'] not in raw else '')
    writefile('followup.json',new)
    print('emoji',em['n'],len(em['inputs']),pred['optimizer']['indices'])
    lock('forward-lock.json',['forward.md','guard.py','run-lock.json','traces.gz','followup.json','properties.json','drift.json','emoji.gz','emoji-forecast.gz','extra_data.py'])
if __name__=='__main__':prepare(Path(sys.argv[1]))

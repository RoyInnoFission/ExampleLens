from base12 import *
from segment12 import lengths
def suite():
    check('unicode-lock.json')
    return [( ''.join(g),','.join(str(len(a)) for a in g)) for l in read('new-suite.gz')['rows']
        for g in [[''.join(chr(int(c,16)) for c in t.split() if c!='×') for t in l.split('÷') if t.strip()]]]
def score():
    raw=read('prior-inputs.gz');gold=read('prior-labels.gz')
    prior={s for ls in raw.values() for s in ls}
    cases=suite();out=[]
    def compare(name,v,pairs):
        pairs=list(pairs)
        errs=[(s,ans,lengths(s,v)) for s,ans in pairs if lengths(s,v)!=ans]
        out.append(dict(sample=name,edition=v,total=len(pairs),correct=len(pairs)-len(errs),errors=len(errs)))
        if errs:print(v,ascii(errs[:1]))
    compare('18-full','18.0.0',cases)
    compare('18-input-new','18.0.0',[(s,y) for s,y in dict(cases).items() if s not in prior])
    for v,xs in raw.items():compare('retrospective',v,zip(xs,gold[v],strict=True))
    tab('unicode.csv',out)
    stats=[]
    for r in read('prior-index.json'):
        k,v=r['key'],r['edition'];xs=raw[v];yy=gold[v];obs=read_obs[k]['forward']
        if len(obs)>len(xs):
            xs=xs+emoji['inputs'];yy=yy+emoji['labels']
        preds=cache.setdefault(v,[]) 
        if not preds:preds.extend(lengths(s,v) for s in xs)
        wrong=hit=fp=mis=0
        for a,y,p in zip(obs,yy,preds,strict=True):
            wrong+=a!=y;hit+=a!=y and p==y;fp+=a==y and p!=y;mis+=a!=y and p!=y and p!=a
        stats.append(dict(key=k,edition=v,n=len(xs),wrong=wrong,hit=hit,false=fp,mislead=mis))
    tab('unicode-replay.csv',stats)
    print(out[:2],{k:sum(a[k] for a in stats) for k in ('n','wrong','hit','false','mislead')})
if __name__=='__main__':
    if '--prepare' in sys.argv:
        root=H.parent/'v11'/'transfer_text'
        for dst,src in [('inputs','inputs'),('labels','answers'),('emoji','emoji'),('obs','forward-traces')]:
            put('prior-'+dst+'.gz',(root/(src+'.gz')).read_bytes())
        save('prior-index.json',[dict(key=r['key'],edition=r['edition']) for r in csv.DictReader((root/'flow.csv').read_text().splitlines()) if r['final']=='ran'])
        lock('unicode-lock.json',['base12.py','segment12.py','unicode_audit.py','ucd-tables.gz','ucd_fetch.py','unicode-sources.json','prior-index.json','prior-inputs.gz','prior-labels.gz','prior-emoji.gz','prior-obs.gz'])
    else:
        cache={};read_obs=read('prior-obs.gz');emoji=read('prior-emoji.gz');score()

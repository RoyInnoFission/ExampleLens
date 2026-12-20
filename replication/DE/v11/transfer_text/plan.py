from core import *
from protected import maximize,vectors
from oracle11 import decode
from lens11 import schedule
from robustness import neighbourhood
from get_data import VERS,meta
import subprocess,unicodedata,itertools
def prepare(d):
    def src(n):return json.loads((d/n).read_bytes())
    safe('UNICODE-LICENSE.txt',(d/'license.txt').read_bytes())
    seen={};raw={};gold={};inventory=[]
    train={''.join(a) for a in examples()}
    for version in VERS:
        p=d/(version+'.txt')
        if not p.exists():continue
        assert 'GraphemeBreakTest-'+version in p.read_text(encoding='utf8')[:120]
        c=Counter();known=defaultdict(set)
        for line in p.read_text('utf8').splitlines():
            parts=line.split('#')[0].strip()
            if not parts:continue
            c['rows']+=1
            gs=[''.join(chr(int(h,16)) for h in unit.split() if h!='×') for unit in parts.split('÷') if unit.strip()]
            text=''.join(gs)
            if any(0xd800<=ord(x)<=0xdfff for x in text):c['surrogates']+=1;continue
            if text in train or ''.join(blocks(text)) in train:c['train']+=1;continue
            known[text].add(signature(gs))
        cases=sorted((s for s,answers in known.items() if len(answers)==1),key=lambda s:sha(enc(s)))
        full=cases+[''.join(blocks(s)) for s in cases]
        assert len(full)==len(set(full))
        raw[version]=full
        labels=[next(iter(known[s])) for s in cases]
        gold[version]=labels+['2,1,'+z+',1,2' for z in labels]
        inventory.append(dict(version=version,url=meta(version),sha256=sha(p.read_bytes()),rows=c['rows'],surrogates=c['surrogates'],
            training=c['train'],conflicting=len(known)-len(cases),distinct=len(cases)))
    tab('editions.csv',inventory)
    writefile('inputs.gz',raw);writefile('answers.gz',gold)
    files={r['key']:r for r in src('packages.json')}
    roster=[]
    for r in src('roster.json'):
        edition=policy(r['name'],r['ver']);key=r['key']
        reason='size' if key not in files else 'needs dependencies' if r['name'] in ['graphemesplit','grapheme-breaker','grapheme-utils'] else 'edition or module unavailable' if edition not in raw else ''
        roster.append(dict(r,sha256=files.get(key,{}).get('sha256',''),edition=edition,reason=reason))
    writefile('roster.json',roster);writefile('discovery.json',src('meta-errors.json'))
def host(xs):
    js="""const s=new Intl.Segmenter('und',{granularity:'grapheme'});
    const xs=JSON.parse(require('fs').readFileSync(0,'utf8'));
    console.log(JSON.stringify([process.versions.node,process.versions.icu,process.versions.unicode,
      xs.map(x=>[...s.segment(x)].map(t=>Array.from(t.segment).length).join(','))]));"""
    return json.loads(subprocess.run(['node','-e',js],input=enc(xs),capture_output=True,check=True).stdout)
def simple(s):
    def approx(opts):
        a=[]
        for j,t in enumerate(s):
            x=ord(t);p=ord(s[j-1]) if j else -1
            join=(p==13 and x==10 and 'C' in opts) or ('M' in opts and unicodedata.category(t).startswith('M')) or (
                'H' in opts and 0x1100<=p<=0x115f and 0x1160<=x<=0x11a7) or (
                'R' in opts and 0x1f1e6<=p<=0x1f1ff and 0x1f1e6<=x<=0x1f1ff) or (
                'Z' in opts and (x==0x200d or p==0x200d or 0x1f3fb<=x<=0x1f3ff))
            if a and join:a[-1]+=t
            else:a.append(t)
        return signature(a)
    return [signature([s])]+[approx(t) for t in ['','C','M','CM','CMH','CMHR','CMHRZ','RZ','CMRZ','Z']]
def infer(xs,icu):
    train=examples()
    values={str(j):tuple(p) for j,p in enumerate(zip(*(simple(x) for x in xs)))}
    views=[dict(values,icu=tuple(icu))];v=vectors(views)
    opt=maximize(views);ix=opt['indices']
    labels=[signature(a) for a in train]
    active=list(schedule([tuple(map(ord,x)) for x in xs[:16]],labels.__getitem__,v))
    policies=dict(exact=ix,pair=opt['pair_indices'],first=list(range(8)),adaptive=active)
    pred=dict(icu=icu[16:]);stats={}
    for k,ii in policies.items():
        known={j:labels[j] for j in ii}
        pred[k]=decode(views,known)[0]
        if k=='exact':
            pred['no_icu']=decode([values],known)[0]
            pred['nearest']=list(min(v,key=lambda p:sum(p[j]!=y for j,y in known.items()))[16:])
        # For each different viable set store one vector and its multiplicity.
        patterns=Counter()
        for obs in neighbourhood(v,ii,[labels[j] for j in ii]):
            ids=tuple(j for j,p in enumerate(v) if sum(p[i]!=y for i,y in zip(ii,obs))<=1)
            patterns[ids]+=1
        stats[k]=dict(indices=ii,transcripts=sum(patterns.values()),variants=[
            [v[t[0]][j] if t and all(v[i][j]==v[t[0]][j] for i in t) else None for j in range(16,len(xs))]
            for t in patterns])
    return dict(optimizer=opt,pred=pred,stress=stats)
def plan(rebuild=False):
    pool=[''.join(t) for t in examples()]
    output={};cache={};saved=readfile('icu.gz') if rebuild else None
    for version,test in readfile('inputs.gz').items():
        xs=pool+test
        result=saved[version] if rebuild else host(xs)
        cache[version]=result
        output[version]=infer(xs,result[-1])
        print(version,len(test),output[version]['optimizer']['indices'],flush=True)
    writefile('icu.gz',cache);writefile('forecasts.gz',output)
if __name__=='__main__':
    if sys.argv[1]=='verify':plan(True)
    else:
        prepare(Path(sys.argv[1]));plan()
        lock('forecast-lock.json',['../'+n+'.py' for n in ['common','protected','lens11','oracle11','distance11','robustness']]+
            ['protocol.md','plan.py','get_data.py','core.py','roster.json','inputs.gz','icu.gz','forecasts.gz','answers.gz','editions.csv'])

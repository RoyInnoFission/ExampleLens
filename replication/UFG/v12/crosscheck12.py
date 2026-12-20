from base12 import *
import subprocess
def cross(d):
    check('record-lock.json');check('records-run-lock.json')
    versions=read('record-traces.gz');data=read('records.gz')
    patches=[];keys=[]
    for w in read('record-repairs.gz'):
        a,b=data['xs'][w['index']]
        for side in ['before','after']:
            k=w[side];patch=versions[k]['forward'][w['index']][0]
            patches.append([a,patch]);keys.append([k,side,w['index'],b])
    def run(rows):
        r=subprocess.run([sys.executable,'-I','-S','-B',str(H/'cross12.py'),str(d/'python'/'jsonpatch@1.33')],input=enc(rows),capture_output=True,check=True)
        return json.loads(r.stdout)
    direct=run(patches);rev=run(patches[::-1])[::-1]
    assert enc(direct)==enc(rev)
    out=defaultdict(Counter)
    for (k,s,j,y),val in zip(keys,direct,strict=True):
        a=out[k,s];a['n']+=1
        a['rejected' if not val else 'correct' if enc(val[0])==enc(y) else 'wrong']+=1
    save('record-consumer.gz',direct)
    tab('record-consumer.csv',[dict(key=k,side=s,**{t:c[t] for t in ('n','correct','wrong','rejected')}) for (k,s),c in out.items()])
    print([(k,s,dict(v)) for (k,s),v in out.items() if (s=='before' and v['correct']) or (s=='after' and v['correct']!=v['n'])])
if __name__=='__main__':cross(Path(sys.argv[1]).resolve())

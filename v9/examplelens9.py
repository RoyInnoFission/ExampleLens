"""Schedule a suite or predict answers from user-supplied peer observations."""
from common9 import *
import lens9
def run(data):
    if 'candidates' in data:
        names=data['candidates'];q=data.get('query','')
        if not isinstance(names,list) or not names or any(not isinstance(s,str) or not s.strip() for s in names):
            raise ValueError('Provide a nonempty list of test identifiers')
        if len(set(names))!=len(names):raise ValueError('Use unique test identifiers')
        k=int(data.get('budget',8))
        if not 1<=k<=32:raise ValueError('budget must be 1 to 32')
        if not q:
            s=lens9.schedule(names)
            return dict(mode='names',suite=s['examplelens9'][:k],rarity=s['rarity'][:k])
        import learn9
        a,b=[learn9.lgb.Booster(model_file=str(H/(f+'.txt'))) for f in ('anchor','conditional')]
        s=learn9.rank(names,q,a,b)
        return dict(mode='issue',suite=s['protected'][:k],anchor=s['lightgbm'][:k],guaranteed_prefix=min(len(names),k-k//4))
    if not (H/'lens8.py').exists():sys.path.insert(0,str(H.parent/'v8'))
    from lens8 import train
    t=data['target'];cal=data['calibrations'];peers=data['observations']
    if set(cal)!=set(peers):raise ValueError('Peer mismatch')
    keys=sorted(cal)
    bits=train(t,[cal[k] for k in keys]);out=[]
    for y in zip(*(peers[k] for k in keys),strict=True):
        strict=lens9.infer9(bits,y,1);half=lens9.infer9(bits,y,.5)
        assert strict is None or strict==half
        out.append(dict(expected=half,tier='strict' if strict is not None else 'review' if half is not None else 'abstain'))
    return dict(mode='peer',answers=out)
if __name__=='__main__':
    print(json.dumps(run(json.loads(Path(sys.argv[1]).read_bytes())),indent=2))

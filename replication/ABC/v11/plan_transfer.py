from forecast11 import *
from distance11 import design,solve,vectors
def run_transfer():
    verify('design.json')
    lock('transfer-design.json',['design.json','transfer-bank.json','transfer-pool.json','followup.md','plan_transfer.py',
        'distance11.py','extension.py','transfer_collect.py','transfer-archives.json','transfer-releases.json'])
    b=read('transfer-bank.json');pool=read('transfer-pool.json')
    xs=[tuple(v) for v in b['pool']+b['challenge']]
    test=list(range(16,len(xs)));views=[columns(xs,'date',j) for j in (0,1)]
    ix,stats=design(views);print(ix,stats,flush=True)
    save('code.json',dict(indices=ix,**stats))
    data={}
    for name,y in pool.items():
        known={j:y[j] for j in ix}
        active=schedule(xs[:16],y.__getitem__,vectors(views))
        z=solve(views,known,test);z['adaptive']=infer(views,active,test)['el11']
        z.update(peers(xs,known,test));z['v10']=original(xs,known,test)
        data[name]=dict(predictions=z,indices=ix,active=list(active),labels=list(known.values()),order=order(xs,test,known,views,z['el11']),kind='date')
        print(name,flush=True)
    save('transfer-predictions.json',data)
    lock('holdout-lock.json',['transfer-design.json','code.json','transfer-predictions.json'])
if __name__=='__main__':run_transfer()

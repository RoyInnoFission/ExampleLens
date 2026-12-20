from operators11 import *
from lens11 import *
from analyze11 import same
def run():
    verify('forecast-lock.json')
    truth=read('challenge.json');p=read('predictions.json')
    result=[]
    for kind,b in read('bank.json').items():
        xs=b['pool']+b['challenge'];test=list(range(16,len(xs)))
        views=[columns(xs,kind,j) for j in (0,1)]
        for op in ops[kind]:
            z=p[op];ref=truth[op];known=dict(zip(z['indices'],z['labels']))
            assert len(known)==8 and set(known).issubset(range(16))
            assert set(map(tuple,b['pool'])).isdisjoint(map(tuple,b['challenge']))
            assert len(set(map(tuple,b['challenge'])))==len(test)
            for error in [None,*known]:
                noisy=known.copy()
                if error!=None:noisy[error]=norm(float(known[error])+1);assert noisy[error]!=known[error]
                for m,fore in infer(views,noisy,test).items():
                    if error is None:assert fore==z['predictions'][m]
                    result.append(dict(op=op,kind=kind,method=m,changed=error if error!=None else 'clean',
                        n=len(test),issued=sum(v!=None for v in fore),correct=sum(same(v,r) for v,r in zip(fore,ref,strict=True))))
    write('stress.csv',result)
    print('Corruption analysis',len(result))
    for m in sorted(set(x['method'] for x in result)):
        ls=[r for r in result if r['changed']!='clean' and r['method']==m]
        print(m,*[sum(r[k] for r in ls) for k in ['n','issued','correct']])
if __name__=='__main__':run()

from operators11 import *
from lens11 import *
sys.path[:0]=[str(H.parent/n) for n in ['v8','v9','v10']]
import lens10,lens8,lens9,numpy as np
from sklearn.neighbors import KNeighborsClassifier
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LinearRegression
def peers(xs,known,test):
    ids=list(known);y=list(known.values())
    f=np.array([list(x)+[min(x),max(x),sum(x),len(set(x))] for x in xs],float)
    d={'knn':KNeighborsClassifier(n_neighbors=1,algorithm='kd_tree'),
       'tree':DecisionTreeClassifier(random_state=518),'forest':ExtraTreesClassifier(n_estimators=32,random_state=518)}
    answers={};cal=[]
    for name,model in d.items():
        def pred(idx,challenge):
            model.fit(f[idx],[known[i] for i in idx])
            return model.predict(f[challenge]).tolist()
        cal.append([pred([j for j in ids if j!=i],[i])[0] for i in ids])
        answers[name]=pred(ids,test)
    answers['linear']=[norm(z) for z in LinearRegression().fit(f[ids],list(map(float,y))).predict(f[test])]
    bits=lens8.train(y,cal)
    for a in list(zip(*[answers[n] for n in d])):
        for n,v in lens8.decide(bits,a).items():
            if n in ('v7_best','v8','majority'):answers.setdefault(n,[]).append(v)
        answers.setdefault('v9',[]).append(lens9.infer9(bits,a))
    return answers
def original(xs,known,test):
    def predict(k):
        bank=lens10.space(xs,set(k.values()))
        good=[p for p in bank if all(p[i]==y for i,y in k.items())]
        return [consensus(good,j) for j in test]
    return predict(known)
def run(kind,b,pool,only=False):
    xs=[tuple(v) for v in b['pool']+b['challenge']]
    test=list(range(16,len(xs)));poolxs=xs[:16]
    views=[columns(xs,kind,j) for j in (0,1)]
    signatures=list(dict.fromkeys(itertools.chain(*(x.values() for x in views))))
    by={}
    for op in ops[kind]:
        oracle=pool[op].__getitem__
        active=schedule(poolxs,oracle,signatures)
        results=infer(views,active,test)
        if only:
            print(op,len(active),sum(x!=None for x in results['el11']),len(test))
            continue
        first=dict(enumerate(pool[op][:8]))
        results['passive']=infer(views,first,test)['el11']
        results.update(peers(xs,active,test))
        results['v10']=original(xs,active,test)
        own,good,_=lens10.calibrate(xs,list(range(16)),oracle)
        results['v10_own']=[consensus(good,j) for j in test]
        order11=order(xs,test,active,views,results['el11'])
        assert all(len(p)==len(test) for p in results.values())
        by[op]=dict(indices=list(active),labels=list(active.values()),old_indices=list(own),
                    predictions=results,order=order11,kind=kind)
        print(op,len(test),sum(x!=None for x in results['el11']),flush=True)
    return by
if __name__=='__main__':
    verify('design.json')
    out={}
    for kind,b in read('bank.json').items():out.update(run(kind,b,read('pool.json')))
    save('predictions.json',out)
    lock('forecast-lock.json',['predictions.json','design.json'])

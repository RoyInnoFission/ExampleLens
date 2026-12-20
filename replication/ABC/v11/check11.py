from common import *
def check():
    for n in ['design.json','forecast-lock.json','runner-lock.json']:verify(n)
    pred=read('predictions.json');b=read('bank.json');pool=read('pool.json');truth=read('challenge.json')
    assert len(pred)==len(truth)==len(pool)==46
    for k,r in pred.items():
        n=len(b[r['kind']]['challenge'])
        assert len(r['indices'])==len(set(r['indices']))==len(set(r['old_indices']))==8
        assert [pool[k][i] for i in r['indices']]==r['labels']
        assert sorted(r['order'])==list(range(n)) and n==len(truth[k])
        assert all(len(z)==n for z in r['predictions'].values())
    print('Forecast and input checks passed for',len(pred),'tasks')
if __name__=='__main__':check()

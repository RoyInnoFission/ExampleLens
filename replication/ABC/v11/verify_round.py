"""Secondary post hoc check against the original numeric example in issue 133."""
from decimal_run import *
from protected import predict
if __name__=='__main__':
    for f in ['decimal-design.json','decimal-lock.json','decimal-adapter.json']:verify(f)
    rs={r['key']:r for r in read('decimal-releases.json')};h=read('decimal-hashes.json')
    traces=json.loads(gzip.decompress((H/'decimal-traces.json.gz').read_bytes()))
    b=read('decimal-bank.json');x=[12349,4,2];g=reference(x,'HALF_UP')
    assert x not in b['pool']+b['challenge']
    ix=read('decimal-optimum.json')['indices'];y=read('decimal-pool.json')['HALF_UP']
    new=[engine(b['pool']+[x],f) for f in (dec,frac)]
    predicted=predict(new,ix,y,[16])['protected'][0]
    evidence={}
    for ver in ['1.1.1','1.1.2','1.1.3','1.1.4','1.2.0']:
        name='currency.js@'+ver
        assert run(rs[name],h[name],b['challenge'])==traces[name]
        record=run(rs[name],h[name],[x]+b['challenge'][:10])
        assert not record['reverse_differences']['NEAREST']
        evidence[name]=record['forward']['NEAREST'][0]
    item={'input':x,'source':'https://github.com/scurker/currency.js/issues/133','observations':evidence,
          'predicted':predicted,'reference':g,'posthoc':True}
    print(item);save('issue133.json',item)
